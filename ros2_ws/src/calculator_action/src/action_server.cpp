#include <functional>
#include <memory>
#include <thread>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "calculator_action/action/calculator.hpp"

class CalculatorActionServer : public rclcpp::Node
{
public:
  using Calculator = calculator_action::action::Calculator;
  using GoalHandleCalculator = rclcpp_action::ServerGoalHandle<Calculator>;

  explicit CalculatorActionServer(const rclcpp::NodeOptions & options = rclcpp::NodeOptions())
  : Node("calculator_action_server", options)
  {
    using namespace std::placeholders;

    this->action_server_ = rclcpp_action::create_server<Calculator>(
      this,
      "calculator",
      std::bind(&CalculatorActionServer::handle_goal, this, _1, _2),
      std::bind(&CalculatorActionServer::handle_cancel, this, _1),
      std::bind(&CalculatorActionServer::handle_accepted, this, _1));

    RCLCPP_INFO(this->get_logger(), "Calculator Action Server 시작");
  }

private:
  rclcpp_action::Server<Calculator>::SharedPtr action_server_;

  rclcpp_action::GoalResponse handle_goal(
    const rclcpp_action::GoalUUID & uuid,
    std::shared_ptr<const Calculator::Goal> goal)
  {
    (void)uuid;
    RCLCPP_INFO(this->get_logger(), "요청 받음: %.2f %s %.2f",
      goal->num1, goal->operator_.c_str(), goal->num2);
    return rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE;
  }

  rclcpp_action::CancelResponse handle_cancel(
    const std::shared_ptr<GoalHandleCalculator> goal_handle)
  {
    (void)goal_handle;
    RCLCPP_INFO(this->get_logger(), "취소 요청 받음");
    return rclcpp_action::CancelResponse::ACCEPT;
  }

  void handle_accepted(const std::shared_ptr<GoalHandleCalculator> goal_handle)
  {
    std::thread{std::bind(&CalculatorActionServer::execute, this, _1), goal_handle}.detach();
  }

  void execute(const std::shared_ptr<GoalHandleCalculator> goal_handle)
  {
    RCLCPP_INFO(this->get_logger(), "계산 시작...");

    const auto goal = goal_handle->get_goal();
    auto feedback = std::make_shared<Calculator::Feedback>();
    auto result = std::make_shared<Calculator::Result>();

    // 5초 대기하며 1초마다 카운트 피드백 전송
    for (int i = 1; i <= 5; ++i) {
      if (goal_handle->is_canceling()) {
        goal_handle->canceled(result);
        RCLCPP_INFO(this->get_logger(), "취소됨");
        return;
      }

      feedback->count = i;
      goal_handle->publish_feedback(feedback);
      RCLCPP_INFO(this->get_logger(), "피드백: %d초", i);

      std::this_thread::sleep_for(std::chrono::seconds(1));
    }

    // 연산 수행
    if (goal->operator_ == "+") {
      result->result = goal->num1 + goal->num2;
    } else if (goal->operator_ == "-") {
      result->result = goal->num1 - goal->num2;
    } else if (goal->operator_ == "*") {
      result->result = goal->num1 * goal->num2;
    } else if (goal->operator_ == "/") {
      if (goal->num2 != 0) {
        result->result = goal->num1 / goal->num2;
      } else {
        RCLCPP_ERROR(this->get_logger(), "0으로 나눌 수 없음");
        goal_handle->abort(result);
        return;
      }
    } else {
      RCLCPP_ERROR(this->get_logger(), "잘못된 연산자");
      goal_handle->abort(result);
      return;
    }

    goal_handle->succeed(result);
    RCLCPP_INFO(this->get_logger(), "결과: %.2f", result->result);
  }
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<CalculatorActionServer>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
