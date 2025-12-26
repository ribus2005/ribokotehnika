#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class Gonshik(Node):
    def __init__(self):
        super().__init__('gonshik')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.angular_speed = 4.0
        self.change = 0.1

    def timer_callback(self):
        msg = Twist()
        msg.linear.x = 6.0
        msg.angular.z = float(self.angular_speed)
        self.angular_speed -= self.change

        if self.angular_speed <= 4:
            self.change = -0.1
        if self.angular_speed > 10:
            self.change = 0.1
        
        self.pub.publish(msg)

def main():
    rclpy.init()
    node = Gonshik()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()