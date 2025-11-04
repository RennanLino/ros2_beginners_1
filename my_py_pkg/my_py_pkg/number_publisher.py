import rclpy
from example_interfaces.msg import Int64
from rcl_interfaces.msg import SetParametersResult
from rclpy import Parameter

from rclpy.node import Node


class NumberPublisherNode(Node):
    def __init__(self):
        super().__init__("number_publisher")
        self.declare_parameter("number", 2)
        self.declare_parameter("timer_period", 1.0)
        self.number_ = self.get_parameter("number").value
        self.timer_period_ = self.get_parameter("timer_period").value
        self.add_on_set_parameters_callback(self.parameter_callback)

        self.number_publisher_ = self.create_publisher(Int64, "number", 10)
        self.timer_ = self.create_timer(self.timer_period_, self.publish_number)
        self.get_logger().info("number_publisher has started.")

    def publish_number(self):
        msg = Int64()
        msg.data = self.number_
        self.number_publisher_.publish(msg)

    def parameter_callback(self, params: list[Parameter]):
        for param in params:
            if param.name == "number":
                self.number_ = param.value

        result = SetParametersResult()
        result.reason = "Parameters has been updated."
        result.successful = True
        return result
            # elif param.name == "timer_period":
            #     self.timer_.destroy()
            #     self.timer_period_ = param.value
            #     self.timer_ = self.create_timer(self.timer_period_, self.publish_number)

def main(args=None):
    rclpy.init(args=args)
    node = NumberPublisherNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
