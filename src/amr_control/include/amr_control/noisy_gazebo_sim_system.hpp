#ifndef AMR_CONTROL__NOISY_GAZEBO_SIM_SYSTEM_HPP_
#define AMR_CONTROL__NOISY_GAZEBO_SIM_SYSTEM_HPP_

#include <map>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>

#include "gz_ros2_control/gz_system_interface.hpp"

namespace amr_control
{

/**
 * @brief Gazebo Sim ros2_control hardware interface for velocity-driven differential wheels
 *        that injects realistic wheel encoder noise and slip drift into joint states so
 *        joint_state_broadcaster and diff_drive_controller operate on noisy encoder data.
 */
class NoisyGazeboSimSystem : public gz_ros2_control::GazeboSimSystemInterface
{
public:
  hardware_interface::CallbackReturn on_init(
    const hardware_interface::HardwareComponentInterfaceParams & params) override;

  bool initSim(
    rclcpp::Node::SharedPtr & model_nh,
    std::map<std::string, sim::Entity> & joints,
    const hardware_interface::HardwareInfo & hardware_info,
    sim::EntityComponentManager & _ecm,
    unsigned int update_rate) override;

  hardware_interface::return_type read(
    const rclcpp::Time & time,
    const rclcpp::Duration & period) override;

  hardware_interface::return_type write(
    const rclcpp::Time & time,
    const rclcpp::Duration & period) override;

private:
  struct JointStateTrack
  {
    std::string name;
    sim::Entity entity{sim::kNullEntity};
    double prev_true_pos{0.0};
    double drift_offset{0.0};
    bool initialized{false};
  };

  double parse_double_param(
    const std::unordered_map<std::string, std::string> & params,
    const std::string & key,
    double default_value) const;

  sim::EntityComponentManager * ecm_{nullptr};
  std::vector<JointStateTrack> joints_;

  double position_noise_stddev_{0.002};
  double velocity_noise_stddev_{0.03};
  double wheel_slip_bias_{0.015};

  std::mt19937 rng_{42};
  std::normal_distribution<double> normal_dist_{0.0, 1.0};
};

}  // namespace amr_control

#endif  // AMR_CONTROL__NOISY_GAZEBO_SIM_SYSTEM_HPP_
