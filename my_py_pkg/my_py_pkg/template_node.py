import rclpy
from rclpy.node import Node


class MyNode(Node):
    def __init__(self):
        self.name = "name"
        super().__init__(self.name)
        self.get_logger().info(f"{self.name} has started.")

def main(args=None):
    rclpy.init(args=args)
    node = MyNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
