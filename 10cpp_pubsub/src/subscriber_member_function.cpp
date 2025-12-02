#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using std::placeholders::_1;

/* cpp_pubsub/src 폴더에 subscriber_member_function.cpp 생성 */

class MinimalSubscriber : public rclcpp::Node
{
public:
  // 생성자: 노드 이름 초기화 및 구독 설정
  MinimalSubscriber()
    : Node("minimal_subscriber")
  {
    // String 메시지 타입으로 "topic"이라는 토픽을 구독하는 Subscriber 생성
    // 큐 깊이는 10이며, 메시지를 수신하면 topic_callback 함수 호출
    subscription_ = this->create_subscription<std_msgs::msg::String>(
      "topic", 
      10, 
      std::bind(&MinimalSubscriber::topic_callback, this, _1));
  }

private:
  // 메시지를 수신했을 때 호출될 콜백 함수
  void topic_callback(const std_msgs::msg::String::SharedPtr msg) const
  {
    // 수신된 메시지 내용을 로그로 출력
    RCLCPP_INFO(this->get_logger(), "I heard: '%s'", msg->data.c_str());
  }
  
  // 멤버 변수 선언
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscription_; // 구독 객체 포인터
};

// 메인 함수
int main(int argc, char * argv[])
{
  // rclcpp 시스템 초기화
  rclcpp::init(argc, argv);
  
  // MinimalSubscriber 노드를 생성하고 스핀(노드 실행)
  // 스핀 함수는 노드의 콜백(여기서는 구독 콜백)이 실행되도록 이벤트 루프를 시작합니다.
  rclcpp::spin(std::make_shared<MinimalSubscriber>());
  
  // 스핀이 종료되면 (예: Ctrl+C) rclcpp 시스템 종료
  rclcpp::shutdown();
  
  return 0;
}