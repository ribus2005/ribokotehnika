# Copyright 2016 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import rclpy
from rclpy.node import Node

from std_msgs.msg import String
from geometry_msgs.msg import Twist
from geometry_msgs.msg import Vector3

class MinimalPublisher(Node):

    def __init__(self, topic):
        super().__init__('minimal_publisher')
        self.publisher_ = self.create_publisher(Twist, topic, 10)

    def publish(self, linear, angular):
        msg = Twist()

        linvec = Vector3()
        angvec = Vector3()

        linvec.x, linvec.y, linvec.z = linear
        angvec.x, angvec.y, angvec.z = angular

        msg.linear = linvec
        msg.angular = angvec

        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg)

class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('minimal_subscriber')
        self.subscription = self.create_subscription(
            String,
            'RibaTopic',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning
        
        self.PersonalPublisher = MinimalPublisher('/turtle1/cmd_vel')
        self.get_logger().info("created publisher for topic /turtle1/cmd_vel")
        

    def listener_callback(self, msg):
        self.get_logger().info('I heard: "%s"' % msg.data)
        if msg.data == "go right":
            self.PersonalPublisher.publish((0.0, 0.0, 0.0), (0.0, 0.0, -1.0))
        elif msg.data == "go left":
            self.PersonalPublisher.publish((0.0, 0.0, 0.0), (0.0, 0.0, 1.0))
        elif msg.data == "go forward":
            self.PersonalPublisher.publish((1.0, 0.0, 0.0), (0.0, 0.0, 0.0))
        elif msg.data == "go backward":
            self.PersonalPublisher.publish((-1.0, 0.0, 0.0), (0.0, 0.0, 0.0))


def main(args=None):
    rclpy.init(args=args)

    minimal_subscriber = MinimalSubscriber()

    rclpy.spin(minimal_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    minimal_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
