#include "amr_control/noisy_gazebo_sim_system.hpp"

#include <cmath>
#include <stdexcept>

#include <gz/sim/components/JointPosition.hh>
#include <gz/sim/components/JointVelocity.hh>
#include <gz/sim/components/JointVelocityCmd.hh>

#include "hardware_interface/types/hardware_interface_type_values.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"

namespace amr_control
{

double NoisyGazeboSimSystem::parse_double_param(
  const std::unordered_map<std::string, std::string> & params,
  const std::string & key,
  double default_value) const
{
  const auto it = params.find(key);
  if (it == params.end()) {
    return default_value;
  }
  try {
    return std::stod(it->second);
  } catch (const std::exception &) {
    return default_value;
  }
}

hardware_interface::CallbackReturn NoisyGazeboSimSystem::on_init(
  const hardware_interface::HardwareComponentInterfaceParams & params)
{
  const auto ret = gz_ros2_control::GazeboSimSystemInterface::on_init(params);
  if (ret != hardware_interface::CallbackReturn::SUCCESS) {
    return ret;
  }

  position_noise_stddev_ = parse_double_param(
    info_.hardware_parameters, "position_noise_stddev", 0.002);
  velocity_noise_stddev_ = parse_double_param(
    info_.hardware_parameters, "velocity_noise_stddev", 0.03);
  wheel_slip_bias_ = parse_double_param(
    info_.hardware_parameters, "wheel_slip_bias", 0.015);

  RCLCPP_INFO(
    rclcpp::get_logger("NoisyGazeboSimSystem"),
    "Configured noisy encoder hardware: pos_std=%.4f rad, vel_std=%.4f rad/s, slip_bias=%.4f",
    position_noise_stddev_, velocity_noise_stddev_, wheel_slip_bias_);

  return hardware_interface::CallbackReturn::SUCCESS;
}

bool NoisyGazeboSimSystem::initSim(
  rclcpp::Node::SharedPtr & model_nh,
  std::map<std::string, sim::Entity> & joints,
  const hardware_interface::HardwareInfo & hardware_info,
  sim::EntityComponentManager & _ecm,
  unsigned int update_rate)
{
  (void)update_rate;
  nh_ = model_nh;
  ecm_ = &_ecm;
  joints_.clear();

  for (const auto & joint_info : hardware_info.joints) {
    const auto it = joints.find(joint_info.name);
    if (it == joints.end()) {
      RCLCPP_ERROR(
        nh_->get_logger(), "Joint '%s' not found in Gazebo simulation",
        joint_info.name.c_str());
      return false;
    }

    const sim::Entity entity = it->second;
    if (!ecm_->EntityHasComponentType(entity, gz::sim::components::JointPosition::typeId)) {
      ecm_->CreateComponent(entity, gz::sim::components::JointPosition());
    }
    if (!ecm_->EntityHasComponentType(entity, gz::sim::components::JointVelocity::typeId)) {
      ecm_->CreateComponent(entity, gz::sim::components::JointVelocity());
    }

    JointStateTrack track;
    track.name = joint_info.name;
    track.entity = entity;
    joints_.push_back(track);

    RCLCPP_INFO(nh_->get_logger(), "Registered Gazebo joint '%s' in NoisyGazeboSimSystem",
      joint_info.name.c_str());
  }

  return true;
}

hardware_interface::return_type NoisyGazeboSimSystem::read(
  const rclcpp::Time & /*time*/,
  const rclcpp::Duration & /*period*/)
{
  if (!ecm_) {
    return hardware_interface::return_type::ERROR;
  }

  for (auto & track : joints_) {
    const auto * pos_comp = ecm_->Component<gz::sim::components::JointPosition>(track.entity);
    const auto * vel_comp = ecm_->Component<gz::sim::components::JointVelocity>(track.entity);

    const double true_pos = (pos_comp && !pos_comp->Data().empty()) ? pos_comp->Data()[0] : 0.0;
    const double true_vel = (vel_comp && !vel_comp->Data().empty()) ? vel_comp->Data()[0] : 0.0;

    double delta_pos = 0.0;
    if (track.initialized) {
      delta_pos = true_pos - track.prev_true_pos;
    } else {
      track.initialized = true;
    }
    track.prev_true_pos = true_pos;

    // Asymmetric wheel slip / effective radius bias + random walk when wheel moves
    if (std::abs(delta_pos) > 1e-6) {
      const double sign_bias = (track.name.find("left") != std::string::npos) ? 1.0 : -1.0;
      const double step_slip = delta_pos * (sign_bias * wheel_slip_bias_) +
        std::abs(delta_pos) * 0.01 * normal_dist_(rng_);
      track.drift_offset += step_slip;
    }

    const double pos_jitter = position_noise_stddev_ * normal_dist_(rng_);
    const double vel_jitter = velocity_noise_stddev_ * normal_dist_(rng_);

    const std::string pos_if = track.name + "/" + hardware_interface::HW_IF_POSITION;
    const std::string vel_if = track.name + "/" + hardware_interface::HW_IF_VELOCITY;

    if (has_state(pos_if)) {
      set_state<double>(pos_if, true_pos + track.drift_offset + pos_jitter);
    }
    if (has_state(vel_if)) {
      set_state<double>(vel_if, true_vel + vel_jitter);
    }
  }

  return hardware_interface::return_type::OK;
}

hardware_interface::return_type NoisyGazeboSimSystem::write(
  const rclcpp::Time & /*time*/,
  const rclcpp::Duration & /*period*/)
{
  if (!ecm_) {
    return hardware_interface::return_type::ERROR;
  }

  for (const auto & track : joints_) {
    const std::string cmd_if = track.name + "/" + hardware_interface::HW_IF_VELOCITY;
    if (!has_command(cmd_if)) {
      continue;
    }
    const double raw_cmd = get_command<double>(cmd_if);
    const double cmd_vel = std::isfinite(raw_cmd) ? raw_cmd : 0.0;
    ecm_->SetComponentData<gz::sim::components::JointVelocityCmd>(track.entity, {cmd_vel});
  }

  return hardware_interface::return_type::OK;
}

}  // namespace amr_control

PLUGINLIB_EXPORT_CLASS(
  amr_control::NoisyGazeboSimSystem,
  gz_ros2_control::GazeboSimSystemInterface)
