import sys
from math import sin, cos, atan2, pi, sqrt
from time import sleep 

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist, Vector3

from turtlesim.msg import Pose


class Position(Node):
    def __init__(self, topic_name='/turtle1/pose'):
        super().__init__('tutel_position')
        self.subscription = self.create_subscription(
            Pose,
            topic_name,
            self.listener_callback,
            10)
        self.position = None

    def listener_callback(self, msg):
        self.position = msg
        self.get_logger().info(f'read position from tutel {msg.x:.2f} {msg.y:.2f} {msg.theta:.2f}')

    def get_position(self):
        rclpy.spin_once(self)
        return self.position
    
class publisher(Node):
    def __init__(self, topic_name='/turtle1/cmd_vel'):
        super().__init__('moveto_publisher')
        self.publisher_ = self.create_publisher(Twist, topic_name, 10)
    
    def publish_angle(self, alpha):
        msg = Twist()

        linvec = Vector3()
        linvec.x, linvec.y, linvec.z = (0.0, 0.0, 0.0)
        
        angvec = Vector3()
        angvec.x, angvec.y, angvec.z = (0.0, 0.0, float(alpha))

        msg.linear = linvec
        msg.angular = angvec

        self.publisher_.publish(msg)
        
        self.get_logger().info(f'post angle to tutel {alpha:.2f}')

    def publish_speed(self, speed):
        msg = Twist()

        linvec = Vector3()
        linvec.x, linvec.y, linvec.z = (speed, 0.0, 0.0)
        
        angvec = Vector3()
        angvec.x, angvec.y, angvec.z = (0.0, 0.0, 0.0)

        msg.linear = linvec
        msg.angular = angvec

        self.publisher_.publish(msg)
        
        self.get_logger().info(f'post speed to tutel {speed:.2f}')



class MoveTo():
    def __init__(self, tutrle_tracker, vel_publisher):
        self.tracker = tutrle_tracker
        self.publisher = vel_publisher

    def moveto(self, xt, yt, thetat):

        pos = self.tracker.get_position()

        dx = xt - pos.x
        dy = yt - pos.y
        
        target_angle = atan2(dy, dx)

        alpha = target_angle - pos.theta
        self.publisher.publish_angle(alpha)
        sleep(1.1)
        
        distance = sqrt((xt - pos.x)**2 + (yt - pos.y)**2)

        self.publisher.publish_speed(distance)
        sleep(1.1)        

        pos = self.tracker.get_position()
        alpha = thetat - pos.theta

        self.publisher.publish_angle(alpha)
        sleep(1.1)

                

def main():
    rclpy.init()

    turtle_position = Position()
    vel_publisher = publisher()

    mover = MoveTo(turtle_position, vel_publisher)

    mover.moveto(float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]))


    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    turtle_position.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()