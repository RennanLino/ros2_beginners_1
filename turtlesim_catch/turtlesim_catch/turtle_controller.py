import math
from functools import partial

from my_robot_interfaces.msg import TurtleArray
from my_robot_interfaces.srv import CatchTurtle
from numpy.ma import sqrt

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose


class TurtleControllerNode(Node):
    def __init__(self):
        self.name = "turtle_controller"
        super().__init__(self.name)
        self.current_pose = None
        self.target_turtle = None

        self.declare_parameter("catch_closest_turtle_first", True)
        self.catch_closest_turtle_first = self.get_parameter("catch_closest_turtle_first").value

        self.pose_subscriber = self.create_subscription(Pose, "turtle1/pose", self.callback_pose, 10)
        self.alive_turtles_subscriber = self.create_subscription(TurtleArray, "alive_turtles", self.callback_alive_turtles, 10)

        self.cmd_vel_publisher = self.create_publisher(Twist, "turtle1/cmd_vel", 10)

        self.catch_turtle_client = self.create_client(CatchTurtle, "catch_turtle")
        self.control_loop_timer = self.create_timer(0.01, self.control_loop)
        self.get_logger().info(f"{self.name} has started.")

    def callback_pose(self, msg: Pose):
        self.current_pose = msg

    def callback_alive_turtles(self, msg: TurtleArray):
        if len(msg.turtles) == 0:
            return

        target_turtle = msg.turtles[0]
        if self.catch_closest_turtle_first:
            target_turtle = min(
                msg.turtles,
                key=lambda turtle: sqrt(abs(turtle.x - self.current_pose.x)**2 + abs(turtle.y - self.current_pose.y)**2))

        self.target_turtle = target_turtle

    def control_loop(self):
        if self.current_pose is None or self.target_turtle is None:
            return

        x_delta = self.target_turtle.x - self.current_pose.x
        y_delta = self.target_turtle.y - self.current_pose.y
        linear_x = sqrt(x_delta ** 2 + y_delta ** 2)

        request = Twist()

        if linear_x > 0.5:
            request.linear.x = linear_x * 2

            target_theta = math.atan2(y_delta, x_delta)
            angular_z = target_theta - self.current_pose.theta

            if angular_z > math.pi:
                angular_z -= 2 * math.pi
            elif angular_z < -math.pi:
                angular_z += 2 * math.pi

            request.angular.z = angular_z * 6
        else:
            request.linear.x = 0.0
            request.angular.z = 0.0
            self.catch_turtle(self.target_turtle.name)
            self.target_turtle = None

        self.cmd_vel_publisher.publish(request)

    def catch_turtle(self, turtle_name):
        request = CatchTurtle.Request()
        request.name = turtle_name

        future = self.catch_turtle_client.call_async(request)
        future.add_done_callback(partial(self.callback_catch_turtle, request=request))

    def callback_catch_turtle(self, future, request: CatchTurtle.Request):
        response: CatchTurtle.Response = future.result()
        if not response.success:
            self.get_logger().warn(f"Failed to remove turtle {request.name}")

def main(args=None):
    rclpy.init(args=args)
    node = TurtleControllerNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
