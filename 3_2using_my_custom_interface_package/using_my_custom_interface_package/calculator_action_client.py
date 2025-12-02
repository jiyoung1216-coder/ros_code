import sys
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from action_msgs.msg import GoalStatus

from msg_interface_example.action import Calculator

class CalculatorActionClient(Node):

    def __init__(self):
        super().__init__('calculator_action_client')
        self._action_client = ActionClient(self, Calculator, 'calculator')

    def send_goal(self, num_a, num_b, operation):
        goal_msg = Calculator.Goal()
        goal_msg.num_a = num_a
        goal_msg.num_b = num_b
        goal_msg.operation = operation

        self._action_client.wait_for_server()
        self.get_logger().info(f'Sending calculation request: {num_a} {operation} {num_b}')

        self._send_goal_future = self._action_client.send_goal_async(goal_msg,
                                                                    feedback_callback=self.feedback_callback)

        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected :(')
            return

        self.get_logger().info('Goal accepted :)')

        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        action_status = future.result().status
        result = future.result().result

        if action_status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('Calculation succeeded!')
            self.get_logger().info(f'Result: {result.answer}')
        else:
            self.get_logger().info('Calculation failed!')

        rclpy.shutdown()

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Loading progress: {feedback.loading_count}/10')

def main(args=None):
    rclpy.init(args=args)

    if len(sys.argv) != 4:
        print("Usage: ros2 run using_my_custom_interface_package calculator_action_client <num_a> <operation> <num_b>")
        print("Example: ros2 run using_my_custom_interface_package calculator_action_client 10 + 5")
        print("Supported operations: +, -, *, /")
        return

    try:
        num_a = int(sys.argv[1])
        operation = sys.argv[2]
        num_b = int(sys.argv[3])
        
        if operation not in ['+', '-', '*', '/']:
            print("Error: Supported operations are +, -, *, /")
            return
            
    except ValueError:
        print("Error: num_a and num_b must be integers")
        return

    action_client = CalculatorActionClient()
    action_client.send_goal(num_a, num_b, operation)

    rclpy.spin(action_client)

if __name__ == '__main__':
    main()
