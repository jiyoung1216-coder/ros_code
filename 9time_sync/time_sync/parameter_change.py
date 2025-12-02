from rcl_interfaces.msg import Parameter, ParameterType, ParameterValue
from rcl_interfaces.srv import SetParameters
import sys
import rclpy
from rclpy.node import Node


class MinimalClientAsync(Node):

    def __init__(self):
        super().__init__('minimal_client_async')
        self.offset_client = self.create_client(SetParameters, 'one_second_publisher/set_parameters') # 파라미터 변경 서비스 클라이언트 정의

        wait_count = 1
        while not self.offset_client.wait_for_service(timeout_sec=1.0): 
            if wait_count > 3:
                self.get_logger().info('service not available, waiting again...')
                return False
            wait_count += 1

    def set_offset_parameter(self):
        
        request = SetParameters.Request()
        paramter = ParameterValue(type=ParameterType.PARAMETER_INTEGER, integer_value=5)
        request.parameters = [Parameter(name='offset', value=paramter)]
        return self.call_service(self.offset_client, request)

    def call_service(self, service_client, request):
        self.future = service_client.call_async(request)
        return True


def main(args=None):
    rclpy.init(args=args)

    minimal_client = MinimalClientAsync() # 서비스 클라이언트 선언
    minimal_client.set_offset_parameter() # 서비스 요청 보내기

    while rclpy.ok():
        rclpy.spin_once(minimal_client) # 서비스 요청은 한번만(spin_once)
        if minimal_client.future.done(): # 서비스 응답을 기다리며 while문을 돌다가, 응답이 오면 종료
            try:
                response = minimal_client.future.result() # 서비스 결과 받아오기
            except Exception as e: # 서비스 결과에 에러가 있을 경우
                minimal_client.get_logger().info(
                    'Service call failed %r' % (e,))
            break

    minimal_client.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()