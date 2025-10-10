import sys

from name_interface.srv import FullNameSumService
import rclpy
from rclpy.node import Node

class RibaClient(Node):
    def __init__(self):
        super().__init__('RibaClient')
        self.cli = self.create_client(FullNameSumService, 'FullNameSumService')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = FullNameSumService.Request()
    
    def send_request(self, last_name, name, first_name):
        print(self.req.get_fields_and_field_types())
        self.req.last_name.data = last_name
        self.req.name.data = name
        self.req.first_name.data = first_name

        return self.cli.call_async(self.req)
    
def main():
    rclpy.init()

    client = RibaClient()

    future = client.send_request(sys.argv[1], sys.argv[2], sys.argv[3])

    rclpy.spin_until_future_complete(client, future)

    response = future.result()

    client.get_logger().info(f"sent {sys.argv[1]} {sys.argv[2]} {sys.argv[3]}")
    client.get_logger().info('got ' + response.full_name.data)

    client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
