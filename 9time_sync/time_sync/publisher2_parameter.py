import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
import std_msgs.msg
from time_sync_interface.msg import TimeSyncTest
from rclpy.parameter import Parameter # 파라미터 추가
from rcl_interfaces.msg import SetParametersResult # 파라미터 추가

class HelloworldPublisher(Node):

    def __init__(self):
        super().__init__('Three_second_publisher')
        qos_profile = QoSProfile(depth=10)
        self.publisher = self.create_publisher(TimeSyncTest, 'count2', qos_profile)
        
        self.declare_parameter("frequency", 3) # 파라미터 선언
        self.declare_parameter("offset", 0) # 파라미터 선언

        self.count = 0
        self.offset = self.get_parameter("offset").value # 파라미터 값 불러오기

        self.timer = self.create_timer(self.get_parameter("frequency").value, self.publish_msg) # 파라미터 값 불러오기
        self.add_on_set_parameters_callback(self.update_parameter) # 파라미터 콜백함수 지정

    def publish_msg(self):
        msg = TimeSyncTest()
        msg.header = std_msgs.msg.Header(stamp=self.get_clock().now().to_msg())
        msg.text_a = 'count: {0} + offest {1}'.format(self.count, self.offset)
        self.publisher.publish(msg)
        self.get_logger().info('Published message: {0}'.format(msg.text_a))
        self.count += 1
    
    def update_parameter(self, params): # 파라미터 콜백함수 정의
        for param in params:
            if param.name == "offset" and param.type_ == Parameter.Type.INTEGER:
                self.offset = param.value
            elif param.name == "frequency" and param.type_ == Parameter.Type.INTEGER:
                self.timer = self.create_timer(param.value, self.publish_msg)
        return SetParametersResult(successful=True)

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