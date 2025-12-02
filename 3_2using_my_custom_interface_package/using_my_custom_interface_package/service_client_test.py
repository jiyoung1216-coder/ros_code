from msg_interface_example.srv import PlusService
# 정의한 srv를 import

import sys
import rclpy
from rclpy.node import Node

class MinimalClientAsync(Node):

    def __init__(self):
        super().__init__('minimal_client_async')
        self.cli = self.create_client(PlusService, 'plus')  # 서비스 클라이언트 정의
        while not self.cli.wait_for_service(timeout_sec=1.0):  # 서비스 서버가 켜져 있는지 체크(1초마다)
            self.get_logger().info('service not available, waiting again...')
        self.req = PlusService.Request()  # 정의한 srv 파일의 request 부분을 가져옴

    def send_request(self):
        self.req.a = int(sys.argv[1])
        self.req.b = int(sys.argv[2])  # request 부분에 데이터 삽입
        self.future = self.cli.call_async(self.req)  # 서비스 요청을 보냄(비동기)

def main(args=None):
    rclpy.init(args=args)
    
    minimal_client = MinimalClientAsync()  # 서비스 클라이언트 선언
    minimal_client.send_request()  # 서비스 요청 보내기
    
    while rclpy.ok():
        rclpy.spin_once(minimal_client)  # 서비스 요청은 한번만(spin_once)
        if minimal_client.future.done():  # 서비스 응답을 기다리며 while문을 돌다가, 응답이 오면 종료
            try:
                response = minimal_client.future.result()  # 서비스 결과 받아오기
            except Exception as e:  # 서비스 결과에 에러가 있을 경우
                minimal_client.get_logger().info(
                    'Service call failed %r' % (e,))
            else:  # 서비스 결과가 정상적으로 들어왔을 경우
                minimal_client.get_logger().info(
                    'Result of add_three_ints: for %d + %d = %d' % 
                    (minimal_client.req.a, minimal_client.req.b, response.sum))
            break

if __name__ == '__main__':
    main()