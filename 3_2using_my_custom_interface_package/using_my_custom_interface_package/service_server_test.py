from msg_interface_example.srv import PlusService  # 정의한 srv를 import

import rclpy
from rclpy.node import Node

class MinimalService(Node):

    def __init__(self):
        super().__init__('minimal_service')
        self.srv = self.create_service(PlusService, 'plus', self.add_two_ints_callback)  # 서비스 서버 정의

    def add_two_ints_callback(self, request, response):  # 서비스 요청이 들어왔을 때 동작하는 콜백함수
        response.sum = request.a + request.b
        self.get_logger().info('Incoming request\na: %d b: %d' % (request.a, request.b))
        
        return response

def main(args=None):
    rclpy.init(args=args)
    
    minimal_service = MinimalService()
    rclpy.spin(minimal_service)  # spin을 통해 서비스 서버가 계속 동작할 수 있도록 함
    
    rclpy.shutdown()

if __name__ == '__main__':
    main()