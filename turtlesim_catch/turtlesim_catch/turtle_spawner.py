import math
import random
from functools import partial

from my_robot_interfaces.msg import TurtleArray, Turtle
from my_robot_interfaces.srv import CatchTurtle

import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn, Kill


class TurtleSpawnerNode(Node):
    def __init__(self):
        self.name = "turtle_spawner"
        super().__init__(self.name)
        self.alive_turtles = []

        self.declare_parameter("max_turtles", 10)
        self.max_turtles = self.get_parameter("max_turtles").value

        self.declare_parameter("spawn_period", 0.5)
        self.spawn_period = self.get_parameter("spawn_period").value

        self.spawn_client = self.create_client(Spawn, "spawn")
        self.spawn_timer = self.create_timer(self.spawn_period, self.spawn_turtle)

        self.alive_turtles_publisher = self.create_publisher(TurtleArray, "alive_turtles", 10)

        self.catch_turtle_service = self.create_service(CatchTurtle, "catch_turtle", self.callback_catch_turtle)
        self.kill_client = self.create_client(Kill, "kill")

        self.get_logger().info(f"{self.name} has started.")


    def spawn_turtle(self):
        while not self.spawn_client.wait_for_service(1.0):
            self.get_logger().warn("service not available, waiting again...")

        if len(self.alive_turtles) >= self.max_turtles:
            return

        request = Spawn.Request()
        request.x = random.uniform(0.0, 10)
        request.y = random.uniform(0.0, 10)
        request.theta = random.uniform(0.0, 2 * math.pi)

        future = self.spawn_client.call_async(request)
        future.add_done_callback(partial(self.callback_spawn_turtle, request=request))

    def callback_spawn_turtle(self, future, request: Spawn.Request):
        result = future.result()
        if result.name:
            turtle = Turtle()
            turtle.name = result.name
            turtle.x = request.x
            turtle.y = request.y

            self.alive_turtles.append(turtle)
            self.publish_alive_turtles()

    def callback_catch_turtle(self, request: CatchTurtle.Request, response: CatchTurtle.Response):
        name = request.name
        turtle = next((turtle for turtle in self.alive_turtles if turtle.name == name), None)

        response.success = False
        if turtle:
            self.alive_turtles.remove(turtle)
            self.kill(turtle.name)
            response.success = True

        self.publish_alive_turtles()
        return response

    def kill(self, turtle_name):
        request = Kill.Request()
        request.name = turtle_name
        self.kill_client.call_async(request)

    def publish_alive_turtles(self):
        msg = TurtleArray()
        msg.turtles = self.alive_turtles
        self.alive_turtles_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = TurtleSpawnerNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
