#!/usr/bin/env python3
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist

import numpy as np


class DepthCameraGonshik(Node):
    def __init__(self):
        super().__init__('DepthCameraGonshik')

        self.cmd_pub = self.create_publisher(Twist, '/robot/cmd_vel', 10)

        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        self.create_subscription(Image, '/depth/image', self.image_callback, qos)


    def image_callback(self, msg: Image):
        now = time.time()

        cmd = Twist()

        depth = np.frombuffer(msg.data, dtype=np.float32)
        total = msg.width * msg.height
        depth = depth[:total].reshape((msg.height, msg.width))

        dist = depth[0:msg.height//2, :].min()

        if dist is None:
            cmd.linear.x = 1.0
        elif dist < 3.5:
            cmd.linear.x = 0.0
            if self._throttle_ok(self.last_stop_log, 0.5):
                self.get_logger().info(f'препятствие через {dist}')
                self.last_stop_log = now
        else:
            cmd.linear.x = 1.0



        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = DepthCameraGonshik()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()