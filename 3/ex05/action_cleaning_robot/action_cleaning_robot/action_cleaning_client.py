import sys
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from soso_actions.action import CleaningTask
from std_msgs.msg import String


class PyleVsosActionClient(Node):

    def __init__(self):
        super().__init__('PyleVsos_client')
        self._action_client = ActionClient(self, CleaningTask, 'PyleVsos')

    def execute_command(self, command, area=None):
        goal_msg = CleaningTask.Goal()
        riba = String()
        
        if command == 'clean':
            riba.data = 'clean_square'
            goal_msg.task_type = riba
            goal_msg.area_size = area
        elif command == 'home':
            riba.data = 'return_home'
            goal_msg.task_type = riba
        else:
            self.get_logger().error(f'Unknown command: {command}')
            return None

        self._action_client.wait_for_server()

        send_goal_future = self._action_client.send_goal_async(goal_msg, feedback_callback=self.feedback_callback)
        rclpy.spin_until_future_complete(self, send_goal_future)
        
        if not send_goal_future.done():
            self.get_logger().error('Send goal timeout')
            return None
            
        goal_handle = send_goal_future.result()
        
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected :(')
            return None

        self.get_logger().info('Goal accepted :)')

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        
        if result_future.done():
            result = result_future.result()
            self.get_logger().info(f'Action completed with result: {result.result}')
            return result.result
        else:
            self.get_logger().error('Result timeout')
            return None

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'{feedback.progress_percent}% done')


def main(args=None):
    rclpy.init(args=args)
    action_client = PyleVsosActionClient()
    
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == 'clean':
            if i + 1 < len(sys.argv):
                result = action_client.execute_command('clean', float(sys.argv[i + 1]))
                i += 2
            else:
                print("Error: 'clean' requires area size parameter")
                break
                
        elif sys.argv[i] == 'home':
            result = action_client.execute_command('home')
            i += 1
            
        else:
            print(f"Unknown command: {sys.argv[i]}")
            i += 1
    
    action_client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()