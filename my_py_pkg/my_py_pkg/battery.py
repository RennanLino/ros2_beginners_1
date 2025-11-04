import time
from functools import partial

import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import SetLedState


class BatteryNode(Node):
    def __init__(self):
        self.name = "battery"
        super().__init__(self.name)
        self.state_ = False
        self.set_led_client_ = self.create_client(SetLedState, "set_led")
        self.last_time_battery_state_changed_ = self.get_current_time_seconds()
        self.timer_ = self.create_timer(0.1, self.check_battery_state)
        self.get_logger().info(f"{self.name} has started.")

    def get_current_time_seconds(self):
        seconds, nanoseconds = self.get_clock().now().seconds_nanoseconds()
        return seconds + nanoseconds / 1e9

    def check_battery_state(self):
        time_now = self.get_current_time_seconds()

        delay = 4 if self.state_ else 6
        if time_now - self.last_time_battery_state_changed_ > delay:
            self.state_ = not self.state_
            self.last_time_battery_state_changed_ = time_now
            self.call_set_led(led_number=0, state= not self.state_)
            #self.get_logger().info(f"battery state changed to {self.state_}")

    def call_set_led(self, led_number: int, state: bool):
        while not self.set_led_client_.wait_for_service(1.0):
            self.get_logger().warn("service not available, waiting again...")

        request = SetLedState.Request()
        request.led_number = led_number
        request.state = state

        future = self.set_led_client_.call_async(request)
        future.add_done_callback(partial(self.callback_set_led, request=request))

    def callback_set_led(self, future, request: SetLedState.Request):
        response = future.result()
        self.get_logger().info(f"led_number={request.led_number}, state={request.state}, "
                               f"result={response.success}, message={response.message}")

def main(args=None):
    rclpy.init(args=args)
    node = BatteryNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
