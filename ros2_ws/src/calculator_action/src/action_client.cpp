#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "calculator_action/action/calculator.hpp"

class CalculatorActionClient : public rclcpp::Node
{
public:
  using Calculator = calculator_action::action::Calculator;
  using GoalHandleCalculator = rclcpp_action::ClientGoalHandle<Calculator>;

  explicit CalculatorActionClient(const rclcpp::NodeOptions & options = rclcpp::NodeOptions())
  : Node("calculator_action_client", options)
  {
    this->client_ptr_ = rclcpp_action::create_client<Calculator>(this, "calculator");
  }

  void send_goal(double num1, double num2, const std::string & op)
  {
    if (!this->client_ptr_->wait_for_action_server(std::chrono::seconds(10))) {
      RCLCPP_ERROR(this->get_logger(), "Action 서버를 찾을 수 없음");
      rclcpp::shutdown();
      return;
    }

    auto goal_msg = Calculator::Goal();
    goal_msg.num1 = num1;
    goal_msg.num2 = num2;
    goal_msg.operator_ = op;

    RCLCPP_INFO(this->get_logger(), "목표 전송: %.2f %s %.2f", num1, op.c_str(), num2);

    auto send_goal_options = rclcpp_action::Client<Calculator>::SendGoalOptions();

    send_goal_options.goal_response_callback =
      [this](GoalHandleCalculator::SharedPtr goal_handle) {
        if (!goal_handle) {
          RCLCPP_ERROR(this->get_logger(), "목표가 거부됨");
        } else {
          RCLCPP_INFO(this->get_logger(), "목표 수락됨");
        }
      };

    send_goal_options.feedback_callback =
      [this](GoalHandleCalculator::SharedPtr,
        const std::shared_ptr<const Calculator::Feedback> feedback) {
        RCLCPP_INFO(this->get_logger(), "피드백 수신: %d초", feedback->count);
      };

    send_goal_options.result_callback =
      [this](const GoalHandleCalculator::WrappedResult & result) {
        switch (result.code) {
          case rclcpp_action::ResultCode::SUCCEEDED:
            RCLCPP_INFO(this->get_logger(), "결과: %.2f", result.result->result);
            break;
          case rclcpp_action::ResultCode::ABORTED:
            RCLCPP_ERROR(this->get_logger(), "목표 중단됨");
            break;
          case rclcpp_action::ResultCode::CANCELED:
            RCLCPP_ERROR(this->get_logger(), "목표 취소됨");
            break;
          default:
            RCLCPP_ERROR(this->get_logger(), "알 수 없는 결과");
            break;
        }
        rclcpp::shutdown();
      };

    this->client_ptr_->async_send_goal(goal_msg, send_goal_options);
  }

private:
  rclcpp_action::Client<Calculator>::SharedPtr client_ptr_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);

  if (argc != 4) {
    printf("사용법: ros2 run calculator_action action_client <num1> <operator> <num2>\n");
    printf("예: ros2 run calculator_action action_client 10 + 5\n");
    return 1;
  }

  double num1 = std::stod(argv[1]);
  std::string op = argv[2];
  double num2 = std::stod(argv[3]);

  auto action_client = std::make_shared<CalculatorActionClient>();
  action_client->send_goal(num1, num2, op);
  rclcpp::spin(action_client);
  rclcpp::shutdown();
  return 0;
}
