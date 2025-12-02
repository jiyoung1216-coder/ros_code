import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32

class StepCountPublisher(Node):
    def __init__(self):
        super().__init__('step_count_publisher')
        self.publisher_ = self.create_publisher(Int32, 'step_count', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.count = 0
        
    def timer_callback(self):
        msg = Int32()
        msg.data = self.count
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing step_count: {self.count}')
        self.count += 1

def main(args=None):
    rclpy.init(args=args)
    step_count_publisher = StepCountPublisher()
    rclpy.spin(step_count_publisher)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
