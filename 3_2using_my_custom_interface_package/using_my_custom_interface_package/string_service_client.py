import sys
import rclpy
from rclpy.node import Node
from msg_interface_example.srv import TwoStringService

class StringServiceClient(Node):
    def __init__(self):
        super().__init__('string_service_client')
        self.cli = self.create_client(TwoStringService, 'two_string_service')
        
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')
            
        # 타이머를 사용해서 주기적으로 서비스 호출 (선택사항)
        self.timer = self.create_timer(5.0, self.timer_callback)  # 5초마다 호출
        self.req = TwoStringService.Request()
        self.string_a = "hello"
        self.string_b = "world"
        if len(sys.argv) >= 3:
            self.string_a = sys.argv[1]
            self.string_b = sys.argv[2]
        
    def timer_callback(self):
        self.send_request(self.string_a, self.string_b)
        
    def send_request(self, string_a, string_b):
        self.req.a = string_a
        self.req.b = string_b
        future = self.cli.call_async(self.req)
        future.add_done_callback(self.service_response_callback)
        
    def service_response_callback(self, future):
        try:
            response = future.result()
            self.get_logger().info(f'Result: "{response.result}"')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

def main(args=None):
    rclpy.init(args=args)
    
    string_service_client = StringServiceClient()
    
    try:
        rclpy.spin(string_service_client)  # 계속 실행되도록 변경
    except KeyboardInterrupt:
        pass
    
    rclpy.shutdown()

if __name__ == '__main__':
    main()