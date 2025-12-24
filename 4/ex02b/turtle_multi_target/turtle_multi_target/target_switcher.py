import math

from geometry_msgs.msg import TransformStamped

from turtlesim.msg import Pose
import numpy as np
import rclpy
from rclpy.node import Node

from tf2_ros import TransformBroadcaster
from tf2_ros import TransformListener, Buffer


def quaternion_from_euler(ai, aj, ak):
    ai /= 2.0
    aj /= 2.0
    ak /= 2.0
    ci = math.cos(ai)
    si = math.sin(ai)
    cj = math.cos(aj)
    sj = math.sin(aj)
    ck = math.cos(ak)
    sk = math.sin(ak)
    cc = ci*ck
    cs = ci*sk
    sc = si*ck
    ss = si*sk

    q = np.empty((4, ))
    q[0] = cj*sc - sj*cs
    q[1] = cj*ss + sj*cc
    q[2] = cj*cs - sj*sc
    q[3] = cj*cc + sj*ss

    return q


class Target_Publisher(Node):
    def __init__(self):
        super().__init__('Target_Switcher')
        self.broadcaster = TransformBroadcaster(self)

        self.timer = self.create_timer(0.1, self.broadcast_timer_callback)

        self.switch_threshold = self.declare_parameter(
            'switch_threshold', 1.0).get_parameter_value().double_value

        self.state = 0

        self.radius = 1.5
        self.direction = 1
        self.alpha = 0

        self.targets = ['carrot1', 'carrot2', 'static']

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.distance_timer = self.create_timer(0.5, self.check_distance_callback)

        self.switch_threshold = 1.0

        self.get_logger().info(f"Target switcher is up, current target {self.targets[self.state]}")


    def get_distance_to_target(self):
        try:
            transform = self.tf_buffer.lookup_transform(
                'turtle2',           
                'current_target',    
                rclpy.time.Time(),
                timeout=rclpy.duration.Duration(seconds=0.5))
            
            dx = transform.transform.translation.x
            dy = transform.transform.translation.y
            
            distance = math.sqrt(dx**2 + dy**2)
            
            return distance
            
        except Exception as e:
            self.get_logger().debug(f"Could not get transform: {e}")
            return None
        

    def check_distance_callback(self):
        distance = self.get_distance_to_target()
        
        if distance is not None:
            self.get_logger().info(f'distance to target {distance}')
            
            if distance < self.switch_threshold:
                self.switch_to_next_target()


    def switch_to_next_target(self):
        old_state = self.state
        self.state = (self.state + 1) % 3
        
        self.get_logger().info("=" * 40)
        self.get_logger().info(f"TARGET SWITCHED!")
        self.get_logger().info(f"Reason: turtle2 reached the target (distance < {self.switch_threshold})")
        self.get_logger().info(f"Old target: {self.targets[old_state]}")
        self.get_logger().info(f"New target: {self.targets[self.state]}")
        self.get_logger().info("=" * 40)


    def broadcast_timer_callback(self):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.child_frame_id = 'current_target'


        if self.state == 0:
            t.header.frame_id = 'turtle1'

            t.transform.translation.x = self.radius * self.direction * math.sin(self.alpha)
            t.transform.translation.y = self.radius * self.direction * math.cos(self.alpha)
            t.transform.translation.z = 0.0
            t.transform.rotation.x = 0.0
            t.transform.rotation.y = 0.0
            t.transform.rotation.z = 0.0
            t.transform.rotation.w = 1.0
            self.alpha += (1/180)*3.14

        elif self.state == 1:
            t.header.frame_id = 'turtle3'

            t.transform.translation.x = 0.0
            t.transform.translation.y = 0.0
            t.transform.translation.z = 0.0
            t.transform.rotation.x = 0.0
            t.transform.rotation.y = 0.0
            t.transform.rotation.z = 0.0
            t.transform.rotation.w = 1.0

        else:
            t.header.frame_id = 'world'

            t.transform.translation.x = float(8.0)
            t.transform.translation.y = float(2.0)
            t.transform.translation.z = float(0)
            quat = quaternion_from_euler(
                float(0), float(0), float(0))
            t.transform.rotation.x = quat[0]
            t.transform.rotation.y = quat[1]
            t.transform.rotation.z = quat[2]
            t.transform.rotation.w = quat[3]

        self.broadcaster.sendTransform(t)




def main():
    logger = rclpy.logging.get_logger('logger')
    #no parameters for you i guess
    rclpy.init()
    node = Target_Publisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    rclpy.shutdown()