#action_client.py
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from action_msgs.msg import GoalStatus

from msg_interface_example.action import Fibonacci

class FibonacciActionClient(Node):

    def __init__(self):
        super().__init__('fibonacci_action_client')
        self._action_client = ActionClient(self, Fibonacci, 'fibonacci')  # 클라이언트 정의

    def send_goal(self, order):
        goal_msg = Fibonacci.Goal()  # 정의한 액션 인터페이스의 goal 자료형 선언
        goal_msg.order = order  # 데이터 삽입

        self._action_client.wait_for_server()

        # 클라이언트 정의, 피드백이 들어올 때의 콜백함수 지정
        self._send_goal_future = self._action_client.send_goal_async(goal_msg,
                                                                    feedback_callback=self.feedback_callback)
        # Feedback은 topic으로 들어옴
        # 작업 요청은 service

        # 작업이 완료되어 상태가 변했을 때의 콜백함수 추가
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):  # 처음 요청을 보냈을 때 accept에 대한 콜백함수
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected :(')
            return

        self.get_logger().info('Goal accepted :)')

        # 작업에 대한 결과도 service
        self._get_result_future = goal_handle.get_result_async()  # 결과를 받아옴

        # 결과가 정상적으로 나왔을 때의 콜백함수 추가
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):  # 결과를 받았을 때의 콜백함수
        action_status = future.result().status
        result = future.result().result

        # 작업이 정상적으로 끝나 succeed되었을 때만 출력 (goal_handle.succeed())
        if action_status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('Action succeeded!')
            self.get_logger().info('Result: {0}'.format(result.sequence))

        rclpy.shutdown()

    def feedback_callback(self, feedback_msg):  # 피드백을 받았을 때의 콜백함수
        feedback = feedback_msg.feedback
        self.get_logger().info('Received feedback: {0}'.format(feedback.partial_sequence))

def main(args=None):
    rclpy.init(args=args)

    action_client = FibonacciActionClient()

    action_client.send_goal(10)

    rclpy.spin(action_client)

if __name__ == '__main__':
    main()