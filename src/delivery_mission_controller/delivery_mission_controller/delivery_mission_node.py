#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from geometry_msgs.msg import Twist
from delivery_mission_interfaces.action import DeliveryMission
import time

class DeliveryMissionActionServer(Node):

    def __init__(self):
        super().__init__('delivery_mission_action_server')
        
        self._callback_group = ReentrantCallbackGroup()

        self._action_server = ActionServer(
            self,
            DeliveryMission,
            'delivery_mission',
            execute_callback=self.execute_callback,
            callback_group=self._callback_group,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.get_logger().info('Delivery Mission Action Server has been started.')

    
    def goal_callback(self, _, goal_request):
        self.get_logger().info(f'Received a new delivery goal request: Speed={goal_request.speed}')
        if goal_request.speed <= 0 or goal_request.timeout <= 0:
            self.get_logger().warn('Rejected goal: Speed and timeout must be positive values!')
            return GoalResponse.REJECT()
        return GoalResponse.ACCEPT()

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Received request to cancel the delivery mission.')
        return CancelResponse.ACCEPT()

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing delivery mission...')
        
        speed = goal_handle.request.speed
        pickup_duration = goal_handle.request.pickup_duration
        delivery_duration = goal_handle.request.delivery_duration
        timeout = goal_handle.request.timeout

        feedback_msg = DeliveryMission.Feedback()
        result = DeliveryMission.Result()
        twist_msg = Twist()

        phases = [
            {'name': 'Phase 1: Moving to Pickup', 'duration': pickup_duration, 'speed': speed},
            {'name': 'Phase 2: Picking up Package', 'duration': pickup_duration, 'speed': 0.0},
            {'name': 'Phase 3: Moving to Delivery', 'duration': delivery_duration, 'speed': speed}
        ]

        start_mission_time = time.time()

        for phase in phases:
            feedback_msg.current_phase = phase['name']
            phase_start_time = time.time()
            
            self.get_logger().info(f'Starting {phase["name"]} for {phase["duration"]} seconds.')

            while (time.time() - phase_start_time) < phase['duration']:
                if goal_handle.is_cancel_requested:
                    self.stop_robot()
                    goal_handle.canceled()
                    self.get_logger().warn('Mission Canceled by user.')
                    result.success = False
                    result.message = 'Mission was canceled by the user.'
                    return result

                total_elapsed = time.time() - start_mission_time
                if total_elapsed > timeout:
                    self.stop_robot()
                    goal_handle.abort()
                    self.get_logger().error(f'Mission Aborted: Timeout exceeded! ({total_elapsed:.2f}s > {timeout}s)')
                    result.success = False
                    result.message = 'Mission aborted due to timeout.'
                    return result

                twist_msg.linear.x = float(phase['speed'])
                self.cmd_vel_pub.publish(twist_msg)

                
                remaining_phase_time = phase['duration'] - (time.time() - phase_start_time)
                feedback_msg.remaining_time = max(0.0, remaining_phase_time)
                
                
                goal_handle.publish_feedback(feedback=feedback_msg)

                time.sleep(0.1)

        self.stop_robot()
        goal_handle.succeed()
        self.get_logger().info('Delivery mission completed successfully!')
        result.success = True
        result.message = 'Package delivered successfully to the destination.'
        return result

    def stop_robot(self):
        stop_msg = Twist()
        self.cmd_vel_pub.publish(stop_msg)

def main(args=None):
    rclpy.init(args=args)
    node = DeliveryMissionActionServer()
    
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(node)
    
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()