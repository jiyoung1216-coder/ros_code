#include <chrono>
#include <functional>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

/* This example creates a subclass of Node and uses std::bind to register a
 * member function as a callback from the timer. */

class MinimalPublisher : public rclcpp::Node
{
public:
  // 생성자: 노드 이름 초기화 및 퍼블리셔, 타이머 설정
  MinimalPublisher()
    : Node("minimal_publisher"), count_(0)
  {
    // String 메시지 타입으로 "topic"이라는 토픽에 큐 깊이 10의 퍼블리셔 생성
    publisher_ = this->create_publisher<std_msgs::msg::String>("topic", 10);
    
    // 500ms(0.5초)마다 timer_callback 함수가 호출되도록 타이머 생성
    timer_ = this->create_wall_timer(
      500ms, 
      std::bind(&MinimalPublisher::timer_callback, this)
    );
  }

private:
  // 타이머에 의해 주기적으로 호출될 콜백 함수
  void timer_callback()
  {
    // 발행할 메시지 객체 생성
    auto message = std_msgs::msg::String();
    
    // 메시지 내용 설정: "Hello, world! " + 현재 카운트
    message.data = "Hello, world! " + std::to_string(count_++);
    
    // 로그 출력: 발행하는 메시지 내용 기록
    RCLCPP_INFO(this->get_logger(), "Publishing: '%s'", message.data.c_str());
    
    // 메시지 발행
    publisher_->publish(message);
  }
  
  // 멤버 변수 선언
  rclcpp::TimerBase::SharedPtr timer_;                   // 타이머 객체 포인터
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_; // 퍼블리셔 객체 포인터
  size_t count_;                                        // 발행 횟수를 세는 카운터
};

// 메인 함수
int main(int argc, char * argv[])
{
  // rclcpp 시스템 초기화
  rclcpp::init(argc, argv);
  
  // MinimalPublisher 노드를 생성하고 스핀(노드 실행)
  // 스핀 함수는 노드의 콜백(여기서는 타이머 콜백)이 실행되도록 이벤트 루프를 시작합니다.
  rclcpp::spin(std::make_shared<MinimalPublisher>());
  
  // 스핀이 종료되면 (예: Ctrl+C) rclcpp 시스템 종료
  rclcpp::shutdown();
  
  return 0;
}