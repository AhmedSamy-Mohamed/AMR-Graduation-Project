#include <cmath>
#include <memory>
#include <string>

#include "geometry_msgs/msg/pose_stamped.hpp"
#include "nav2_msgs/action/navigate_to_pose.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"

using NavigateToPose = nav2_msgs::action::NavigateToPose;
using GoalHandleNav = rclcpp_action::ClientGoalHandle<NavigateToPose>;

/**
 * @brief Course-style C++ Nav2 action client (modeled after countdown/src/client.cpp)
 *        that sends a NavigateToPose goal via ROS 2 parameters (goal_x, goal_y, goal_yaw)
 *        and reports navigation feedback and final result.
 */
class NavGoalCommander : public rclcpp::Node
{
public:
  NavGoalCommander()
  : Node("nav_goal_commander")
  {
    goal_x_ = declare_parameter("goal_x", 0.0);
    goal_y_ = declare_parameter("goal_y", 0.0);
    goal_yaw_ = declare_parameter("goal_yaw", 0.0);
    frame_id_ = declare_parameter("frame_id", std::string("map"));

    client_ = rclcpp_action::create_client<NavigateToPose>(this, "navigate_to_pose");

    if (!client_->wait_for_action_server(std::chrono::seconds(15))) {
      RCLCPP_ERROR(get_logger(), "Nav2 navigate_to_pose action server not available");
      rclcpp::shutdown();
      return;
    }

    send_goal();
  }

private:
  void send_goal()
  {
    auto goal_msg = NavigateToPose::Goal();
    goal_msg.pose.header.frame_id = frame_id_;
    goal_msg.pose.header.stamp = now();
    goal_msg.pose.pose.position.x = goal_x_;
    goal_msg.pose.pose.position.y = goal_y_;
    goal_msg.pose.pose.position.z = 0.0;

    const double half_yaw = 0.5 * goal_yaw_;
    goal_msg.pose.pose.orientation.z = std::sin(half_yaw);
    goal_msg.pose.pose.orientation.w = std::cos(half_yaw);

    RCLCPP_INFO(
      get_logger(), "Sending goal: (x=%.2f, y=%.2f, yaw=%.2f) in frame '%s'",
      goal_x_, goal_y_, goal_yaw_, frame_id_.c_str());

    auto options = rclcpp_action::Client<NavigateToPose>::SendGoalOptions();

    options.goal_response_callback =
      [this](const GoalHandleNav::SharedPtr & goal_handle) {
        if (!goal_handle) {
          RCLCPP_ERROR(get_logger(), "Goal was rejected by Nav2");
          rclcpp::shutdown();
        } else {
          RCLCPP_INFO(get_logger(), "Goal accepted by Nav2, navigating...");
        }
      };

    options.feedback_callback =
      [this](GoalHandleNav::SharedPtr, const std::shared_ptr<const NavigateToPose::Feedback> feedback) {
        RCLCPP_INFO_THROTTLE(
          get_logger(), *get_clock(), 2000,
          "Distance remaining: %.2f m | recoveries: %d",
          feedback->distance_remaining, feedback->number_of_recoveries);
      };

    options.result_callback =
      [this](const GoalHandleNav::WrappedResult & result) {
        switch (result.code) {
          case rclcpp_action::ResultCode::SUCCEEDED:
            RCLCPP_INFO(get_logger(), "Navigation goal SUCCEEDED!");
            break;
          case rclcpp_action::ResultCode::ABORTED:
            RCLCPP_ERROR(get_logger(), "Navigation goal ABORTED!");
            break;
          case rclcpp_action::ResultCode::CANCELED:
            RCLCPP_WARN(get_logger(), "Navigation goal CANCELED");
            break;
          default:
            RCLCPP_ERROR(get_logger(), "Unknown navigation result code");
            break;
        }
        rclcpp::shutdown();
      };

    client_->async_send_goal(goal_msg, options);
  }

  rclcpp_action::Client<NavigateToPose>::SharedPtr client_;
  double goal_x_{0.0};
  double goal_y_{0.0};
  double goal_yaw_{0.0};
  std::string frame_id_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<NavGoalCommander>());
  rclcpp::shutdown();
  return 0;
}
