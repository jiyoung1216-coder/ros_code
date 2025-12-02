import rclpy
from rclpy.node import Node
from msg_interface_example.srv import TwoStringService
from std_msgs.msg import Int32

class StringServiceServer(Node):
    def __init__(self):
        super().__init__('string_service_server')
        
        # 서비스 서버 생성
        self.srv = self.create_service(
            TwoStringService, 
            'two_string_service', 
            self.service_callback
        )
        
        # step_count 토픽 구독
        self.subscription = self.create_subscription(
            Int32,
            'step_count',
            self.step_count_callback,
            10
        )
        
        self.current_step_count = 0
        
    def step_count_callback(self, msg):
        self.current_step_count = msg.data
        self.get_logger().info(f'Received step_count: {self.current_step_count}')
        
    def service_callback(self, request, response):
        # 문자열 2개와 step_count를 연결
        result = request.a + request.b + str(self.current_step_count)
        response.result = result
        
        self.get_logger().info(
            f'Service request: a="{request.a}", b="{request.b}", step_count={self.current_step_count}'
        )
        self.get_logger().info(f'Service response: "{result}"')
        
        return response

def main(args=None):
    rclpy.init(args=args)
    string_service_server = StringServiceServer()
    rclpy.spin(string_service_server)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
