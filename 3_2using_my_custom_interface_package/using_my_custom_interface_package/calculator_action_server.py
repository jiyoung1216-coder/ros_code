
import time
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node

from msg_interface_example.action import Calculator

class CalculatorActionServer(Node):

    def __init__(self):
        super().__init__('calculator_action_server')
        self._action_server = ActionServer(
            self,
            Calculator,
            'calculator',
            self.execute_callback)

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing calculation...')
        self.get_logger().info(f'Received: {goal_handle.request.num_a} {goal_handle.request.operation} {goal_handle.request.num_b}')

        feedback_msg = Calculator.Feedback()

        # 10초 동안 카운트하면서 피드백 전송
        for i in range(1, 11):
            feedback_msg.loading_count = i
            self.get_logger().info(f'Loading: {feedback_msg.loading_count}/10')
            goal_handle.publish_feedback(feedback_msg)
            time.sleep(1)

        # 연산 수행
        num_a = goal_handle.request.num_a
        num_b = goal_handle.request.num_b
        operation = goal_handle.request.operation

        try:
            if operation == '+':
                answer = float(num_a + num_b)
            elif operation == '-':
                answer = float(num_a - num_b)
            elif operation == '*':
                answer = float(num_a * num_b)
            elif operation == '/':
                if num_b == 0:
                    self.get_logger().error('Division by zero!')
                    goal_handle.abort()
                    return Calculator.Result()
                answer = float(num_a / num_b)
            else:
                self.get_logger().error(f'Unknown operation: {operation}')
                goal_handle.abort()
                return Calculator.Result()

            self.get_logger().info(f'Calculation completed: {num_a} {operation} {num_b} = {answer}')
            
        except Exception as e:
            self.get_logger().error(f'Calculation error: {str(e)}')
            goal_handle.abort()
            return Calculator.Result()

        goal_handle.succeed()

        result = Calculator.Result()
        result.answer = answer
        return result

def main(args=None):
    rclpy.init(args=args)
    calculator_action_server = CalculatorActionServer()
    rclpy.spin(calculator_action_server)

if __name__ == '__main__':
    main()
