from name_interface.srv import FullNameSumService

import rclpy
from rclpy.node import Node

class RibaService(Node):
    def __init__(self):
        super().__init__('RibaService')
        self.srv = self.create_service(FullNameSumService, 'FullNameSumService', self.FullNameSumService_callback)

    def FullNameSumService_callback(self, request, response):
        response.full_name.data = request.last_name.data + request.name.data + request.first_name.data

        self.get_logger().info("concatenate " + response.full_name.data)
        return response

def main():
    rclpy.init()

    service = RibaService()

    rclpy.spin(service)

    rclpy.shutdown()

if __name__ == '__main__':
    main()
