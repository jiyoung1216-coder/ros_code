import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
import std_msgs.msg
from time_sync_interface.msg import TimeSyncTest

class HelloworldPublisher(Node):

    def __init__(self):
        super().__init__('one_second_publisher')
        qos_profile = QoSProfile(depth=10)
        self.publisher = self.create_publisher(TimeSyncTest, 'count1', qos_profile)
        self.timer = self.create_timer(1, self.publish_msg)
        self.count = 0

    def publish_msg(self):
        msg = TimeSyncTest()
        msg.header = std_msgs.msg.Header(stamp=self.get_clock().now().to_msg())
        msg.text_a = 'count: {0}'.format(self.count)
        self.publisher.publish(msg)
        self.get_logger().info('Published message: {0}'.format(msg.text_a))
        self.count += 1


def main(args=None):
    rclpy.init(args=args)
    node = HelloworldPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Keyboard Interrupt (SIGINT)')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()