#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import math

class LidarGonshik(Node):
    def __init__(self):
        super().__init__('LidarGonshik')

        self.cmd_pub = self.create_publisher(Twist, '/robot/cmd_vel', 10)

        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        self.create_subscription(LaserScan, '/lidarus', self.scan_cb, qos)

        self.start_time = self.get_clock().now()
        self.moving = False

    def scan_cb(self, msg: LaserScan):
        if (self.get_clock().now() - self.start_time).nanoseconds < int(3e9):
            return

        min_dist = -1
        valid_cnt = 0

        for r in msg.ranges:
            if (not math.isnan(r) and not math.isinf(r) and
                msg.range_min <= r <= msg.range_max and r > 0.0):
                valid_cnt += 1
                if r < min_dist:
                    min_dist = r

        msg = Twist()

        if min_dist == -1:
            msg.linear.x = 0.0
        elif min_dist < 2.0:
            msg.linear.x = 0.0
        else:
            msg.linear.x = 0.3

        self.cmd_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = LidarGonshik()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()