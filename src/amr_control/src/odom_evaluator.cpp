#include <chrono>
#include <cmath>
#include <memory>

#include "nav_msgs/msg/odometry.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/utils.hpp"
#include "tf2_geometry_msgs/tf2_geometry_msgs.hpp"

using namespace std::chrono_literals;
using Odometry = nav_msgs::msg::Odometry;

/**
 * @brief Course-style C++ diagnostic node comparing raw noisy wheel odometry
 *        (/diff_drive_controller/odom) against EKF-filtered odometry (/odometry/filtered).
 */
class OdomEvaluator : public rclcpp::Node
{
public:
  OdomEvaluator()
  : Node("odom_evaluator")
  {
    raw_topic_ = declare_parameter("raw_odom_topic", std::string("/diff_drive_controller/odom"));
    filtered_topic_ = declare_parameter("filtered_odom_topic", std::string("/odometry/filtered"));
    log_rate_hz_ = declare_parameter("log_rate_hz", 0.5);

    raw_sub_ = create_subscription<Odometry>(
      raw_topic_, 10,
      [this](const Odometry::SharedPtr msg) {
        last_raw_ = msg;
      });

    filtered_sub_ = create_subscription<Odometry>(
      filtered_topic_, 10,
      [this](const Odometry::SharedPtr msg) {
        last_filtered_ = msg;
      });

    timer_ = create_wall_timer(
      std::chrono::duration<double>(1.0 / log_rate_hz_),
      [this]() {report_comparison();});

    RCLCPP_INFO(
      get_logger(), "Comparing raw odom (%s) vs EKF filtered odom (%s)",
      raw_topic_.c_str(), filtered_topic_.c_str());
  }

private:
  void report_comparison()
  {
    if (!last_raw_ || !last_filtered_) {
      RCLCPP_WARN_THROTTLE(
        get_logger(), *get_clock(), 5000,
        "Waiting for both raw and filtered odometry messages...");
      return;
    }

    const double dx = last_filtered_->pose.pose.position.x - last_raw_->pose.pose.position.x;
    const double dy = last_filtered_->pose.pose.position.y - last_raw_->pose.pose.position.y;
    const double pos_diff = std::hypot(dx, dy);

    const double yaw_raw = tf2::getYaw(last_raw_->pose.pose.orientation);
    const double yaw_filt = tf2::getYaw(last_filtered_->pose.pose.orientation);
    double yaw_diff = yaw_filt - yaw_raw;
    while (yaw_diff > M_PI) {yaw_diff -= 2.0 * M_PI;}
    while (yaw_diff < -M_PI) {yaw_diff += 2.0 * M_PI;}

    RCLCPP_INFO(
      get_logger(),
      "Raw=(%.3f, %.3f, yaw=%.3f) | EKF=(%.3f, %.3f, yaw=%.3f) | Delta: dist=%.4f m, dyaw=%.4f rad",
      last_raw_->pose.pose.position.x, last_raw_->pose.pose.position.y, yaw_raw,
      last_filtered_->pose.pose.position.x, last_filtered_->pose.pose.position.y, yaw_filt,
      pos_diff, yaw_diff);
  }

  std::string raw_topic_;
  std::string filtered_topic_;
  double log_rate_hz_{0.5};

  Odometry::SharedPtr last_raw_;
  Odometry::SharedPtr last_filtered_;

  rclcpp::Subscription<Odometry>::SharedPtr raw_sub_;
  rclcpp::Subscription<Odometry>::SharedPtr filtered_sub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<OdomEvaluator>());
  rclcpp::shutdown();
  return 0;
}
