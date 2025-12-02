import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3

class TurtleCmdPublisher(Node):
    def __init__(self):
        super().__init__('turtle_cmd_publisher') #노드 이름 정의
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10) #서브스크라이버와 토픽 이름 통일해줘야함
        
        self.timer = self.create_timer(0.1, self.publish_cmd)
        self.get_logger().info("turtle_cmd_publisher started")

    def publish_cmd(self): # 토픽에 데이터를 담고, 토픽을 보냄
        msg = Twist() # 메세지 타입 선언
        
        msg.linear = Vector3(x=-2.0, y=0.5, z=0.0)
        msg.angular = Vector3(x=0.0, y=0.0, z=0.0)
        self.publisher_.publish(msg)
        self.get_logger().info(
            f'Publishing: linear(x={msg.linear.x}, y={msg.linear.y}), angular(z={msg.angular.z})'
        )

def main(args=None):
    rclpy.init(args=args)
    node = TurtleCmdPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
