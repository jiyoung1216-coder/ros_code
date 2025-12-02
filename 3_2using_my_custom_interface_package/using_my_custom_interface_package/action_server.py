#action_server.py
import time

import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node

from msg_interface_example.action import Fibonacci

class FibonacciActionServer(Node):

    def __init__(self):
        super().__init__('fibonacci_action_server')
        self._action_server = ActionServer(  # 액션 서버 정의
            self,
            Fibonacci,
            'fibonacci',
            self.execute_callback)

    def execute_callback(self, goal_handle):  # 액션 요청이 들어왔을 때의 콜백함수
        self.get_logger().info('Executing goal...')

        feedback_msg = Fibonacci.Feedback()  # 정의한 액션 인터페이스의 피드백 자료형 선언
        feedback_msg.partial_sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            feedback_msg.partial_sequence.append(  # 피드백에 데이터 삽입
                feedback_msg.partial_sequence[i] + feedback_msg.partial_sequence[i-1])

            self.get_logger().info('Feedback: {0}'.format(feedback_msg.partial_sequence))
            goal_handle.publish_feedback(feedback_msg)  # 피드백 보내기

            time.sleep(1)

        goal_handle.succeed()  # 작업 완료 시 상태를 성공으로 변경

        result = Fibonacci.Result()  # 정의한 액션 인터페이스의 result 자료형 선언
        result.sequence = feedback_msg.partial_sequence  # result에 데이터 삽입
        return result  # 결과 리턴 및 client로 보내기

def main(args=None):
    rclpy.init(args=args)

    fibonacci_action_server = FibonacciActionServer()

    rclpy.spin(fibonacci_action_server)

if __name__ == '__main__':
    main()
