import rclpy
from example_interfaces.msg import Int64
from example_interfaces.srv import SetBool
from rclpy.node import Node


class NumberCounterNode(Node):
    def __init__(self):
        super().__init__("number_counter")
        self.counter = 0
        self.number_subscriber_ = self.create_subscription(Int64, "number", self.callback_number, 10)
        self.number_count_publisher_ = self.create_publisher(Int64, "number_count", 10)
        self.reset_counter_service_ = self.create_service(SetBool, "reset_counter", self.callback_reset_counter)
        self.get_logger().info("number_counter has started.")

    def callback_number(self, msg: Int64):
        self.counter += msg.data
        self.publish_number_counter()

    def publish_number_counter(self):
        msg = Int64()
        msg.data = self.counter
        self.number_count_publisher_.publish(msg)

    def callback_reset_counter(self, request: SetBool.Request, response: SetBool.Response):
        response.success = False
        response.message = "Counter has not been reset."

        if request.data:
            self.counter = 0
            response.success = True
            response.message = "Counter has been reset."

        return response

def main(args=None):
    rclpy.init(args=args)
    node = NumberCounterNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
