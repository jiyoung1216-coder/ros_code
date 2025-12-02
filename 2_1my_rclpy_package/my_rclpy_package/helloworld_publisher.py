#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class HelloWorldPublisher(Node):
    def __init__(self):
        super().__init__('helloworld_publisher')
        self.publisher_ = self.create_publisher(String, 'helloworld', 10)
        timer_period = 1.0  # 1초마다 메시지 발행
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.count = 0

    def timer_callback(self):
        msg = String()
        msg.data = f'Hello World: {self.count}'
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')
        self.count += 1

def main(args=None):
    rclpy.init(args=args)
    helloworld_publisher = HelloWorldPublisher()
    rclpy.spin(helloworld_publisher)
    helloworld_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
