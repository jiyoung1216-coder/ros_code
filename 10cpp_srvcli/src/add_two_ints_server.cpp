#include "rclcpp/rclcpp.hpp"
#include "cpp_srv_interface/srv/add_two_ints.hpp"
#include <memory>

void add(const std::shared_ptr<cpp_srv_interface::srv::AddTwoInts::Request> request,
         std::shared_ptr<cpp_srv_interface::srv::AddTwoInts::Response>      response)
{
  response->sum = request->a + request->b;
  RCLCPP_INFO(rclcpp::get_logger("rclcpp"), "Incoming request\na: %ld" " b: %ld",
              request->a, request->b);
  RCLCPP_INFO(rclcpp::get_logger("rclcpp"), "Sending back response: [%ld]", (long int)response->sum);
}

// (메인 함수는 이미지에 포함되지 않음)
int main(int argc, char **argv)
{
  // 1. ROS 2 시스템 초기화
  // 모든 ROS 2 프로그램의 시작점입니다.
  rclcpp::init(argc, argv);

  // 2. 노드 생성
  // NodeOptions는 기본값을 사용하고, 노드 이름은 'add_two_ints_server'로 지정합니다.
  std::shared_ptr<rclcpp::Node> node = rclcpp::Node::make_shared("add_two_ints_server");

  // 3. 서비스 생성 및 콜백 함수 연결
  // 'add_two_ints'라는 이름으로 서비스를 생성하고, 위에서 정의한 'add' 함수를 연결합니다.
  // 이 때 템플릿 인자로는 서비스 인터페이스 타입을 사용합니다.
  rclcpp::Service<cpp_srv_interface::srv::AddTwoInts>::SharedPtr service =
    node->create_service<cpp_srv_interface::srv::AddTwoInts>("add_two_ints", &add);

  // 4. 요청 대기 (Spin)
  // 노드를 실행하고 들어오는 서비스 요청을 기다립니다.
  // 요청이 들어오면 'add' 콜백 함수가 실행됩니다.
  RCLCPP_INFO(rclcpp::get_logger("rclcpp"), "Ready to add two ints.");
  rclcpp::spin(node);

  // 5. ROS 2 시스템 종료
  // 'spin'이 종료되면 (Ctrl+C 등) ROS 2를 종료합니다.
  rclcpp::shutdown();
}