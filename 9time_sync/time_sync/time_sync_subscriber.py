import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from time_sync_interface.msg import TimeSyncTest

import message_filters # 시간 동기화를 위한 메세지 필터


class HelloworldSubscriber(Node):

    def __init__(self):
        super().__init__('time_sync_subscriber')

        # message_filters를 사용한 subscriber 선언
        # 시간 동기화가 되었을 경우에만 callback함수가 동작하도록 할 것이므로, 각 subscriber에는 callback 및 qos 설정이 없음
        one_second_subscriber = message_filters.Subscriber(self, TimeSyncTest, 'count1')
        three_second_subscriber = message_filters.Subscriber(self, TimeSyncTest, 'count2')

        # ApproximateTimeSynchronizer: slop 이내의 오차범위에서 데이터가 취득되었을 때 동작
        # TimeSynchronizer: 타임스템프가 정확히 일치할 때 동작
        ts = message_filters.ApproximateTimeSynchronizer([one_second_subscriber, three_second_subscriber], queue_size=10, slop=1)
        ts.registerCallback(self.callback)        

    def callback(self, msg1, msg2):
        self.get_logger().info('1: {0}, 2: {1}'.format(msg1.text_a, msg2.text_a))


def main(args=None):
    rclpy.init(args=args)
    node = HelloworldSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Keyboard Interrupt (SIGINT)')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()