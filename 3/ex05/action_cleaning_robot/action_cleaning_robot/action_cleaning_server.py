from math import atan2, pi, sqrt
from time import sleep 
from asyncio import Future 

import rclpy 
from rclpy.action import ActionServer
from rclpy.node import Node

from soso_actions.action import CleaningTask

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

    def listener_callback(self, msg):
        self.future.set_result(msg)
        #self.get_logger().info(f'read position from tutel {msg.x:.2f} {msg.y:.2f} {msg.theta:.2f}')

    def get_position(self):
        self.future = Future()
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()
    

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

    def moveto(self, target):
        xt, yt = target

        pos = self.tracker.get_position()

        dx = xt - pos.x
        dy = yt - pos.y
        
        target_angle = atan2(dy, dx)

        alpha = target_angle - pos.theta
        self.publisher.publish_angle(alpha)
        sleep(1)
        while self.tracker.get_position().angular_velocity != 0.0:
            sleep(0.01)
        
        distance = sqrt((xt - pos.x)**2 + (yt - pos.y)**2)

        self.publisher.publish_speed(distance)
        sleep(1)
        while self.tracker.get_position().linear_velocity != 0.0:
            sleep(0.01)   

        return distance
    
    def get_pos(self):
        return self.tracker.get_position()

class PyleVsosServer(Node):
    def __init__(self, turtle_mover, robot_diameter=0.2, home=(5.5, 5.5)):
        super().__init__('PyleVsos_server')
        self._action_server = ActionServer(
            self,
            CleaningTask,
            'PyleVsos',
            self.execute_callback)
        self.get_logger().info('guten morgen')
        self.home = home
        self.mover = turtle_mover
        self.robot_diameter = robot_diameter
        
    def execute_callback(self, goal_handle):
        task = goal_handle.request.task_type.data

        result = CleaningTask.Result()

        if task == 'return_home':
            self.get_logger().info('return task received')

            feedback_msg = CleaningTask.Feedback()
            feedback_msg.progress_percent = 0
            feedback_msg.current_cleaned_points = 0
            feedback_msg.current_x = self.mover.get_pos().x
            feedback_msg.current_y = self.mover.get_pos().y
            goal_handle.publish_feedback(feedback_msg)

            total_distance = self.mover.moveto(self.home)
            
            goal_handle.succeed()
            result.success = True
            result.total_distance = total_distance
            result.cleaned_points = 0
        elif task == 'clean_square':
            self.get_logger().info('clean task received')

            feedback_msg = CleaningTask.Feedback()
            area_size = goal_handle.request.area_size
            turns = int(area_size // self.robot_diameter)
            total_distance = 0
            for i in range(turns):
                pos = self.mover.get_pos()
                if i % 2 == 0:
                    target = [pos.x, pos.y + area_size]
                else:
                    target = [pos.x, pos.y - area_size]

                total_distance += self.mover.moveto(target)
                if self.mover.get_pos().y - target[1] > 0.1:
                    result.success = False
                    result.total_distance = total_distance
                    result.cleaned_points = (i+1) * 2 - 1
                    goal_handle.abort()
                    return result
                pos = self.mover.get_pos()
                target = [pos.x - self.robot_diameter, pos.y]
                total_distance += self.mover.moveto(target)
                if self.mover.get_pos().x - target[0] > 0.1:
                    result.success = False
                    result.total_distance = total_distance
                    result.cleaned_points = (i+1) * 2
                    goal_handle.abort()
                    return result

                feedback_msg.progress_percent = int((i / turns)*100)
                feedback_msg.current_cleaned_points = i * 2
                feedback_msg.current_x = self.mover.get_pos().x
                feedback_msg.current_y = self.mover.get_pos().y
                goal_handle.publish_feedback(feedback_msg)

            goal_handle.succeed()
            result.success = True
            result.total_distance = total_distance
            result.cleaned_points = turns * 2

        

        return result


def main():
    rclpy.init()

    turtle_tracker = Position()
    turtle_publisher = publisher()

    #turtle_tracker.get_position()

    turtle_mover = MoveTo(turtle_tracker, turtle_publisher)

    pylevsos = PyleVsosServer(turtle_mover)

    rclpy.spin(pylevsos)


if __name__ == '__main__':
    main()