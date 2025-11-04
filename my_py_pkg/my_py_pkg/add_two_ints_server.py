import rclpy
from example_interfaces.srv import AddTwoInts
from rclpy.node import Node


class AddTwoIntsServerNode(Node):
    def __init__(self):
        super().__init__("add_two_ints_server")
        self.server_ = self.create_service(
            AddTwoInts, "add_two_ints", self.callback_add_two_ints)
        self.get_logger().info("add_two_ints_server has started.")

    def callback_add_two_ints(self, request: AddTwoInts.Request, response: AddTwoInts.Response):
        sum = request.a + request.b
        response.sum = sum
        self.get_logger().info(f"a={request.a}, b={request.b}, sum={sum}")
        return response

def main(args=None):
    rclpy.init(args=args)
    node = AddTwoIntsServerNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
