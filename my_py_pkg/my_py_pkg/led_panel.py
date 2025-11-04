import rclpy
from rclpy.node import Node
from my_robot_interfaces.msg import LedStateArray
from my_robot_interfaces.srv import SetLedState


class LEDPanelNode(Node):
    def __init__(self):
        self.name = "led_panel"
        super().__init__(self.name)
        self.declare_parameter("led_states", [0,0,0])
        self.states_ = self.get_parameter("led_states").value
        self.led_panel_state_pub_ = self.create_publisher(LedStateArray, "led_panel_state", 10)
        self.set_led_service_ = self.create_service(SetLedState, "set_led", self.callback_set_led)
        self.timer_ = self.create_timer(1, self.publish_led_panel_state)
        self.get_logger().info(f"{self.name} has started.")

    def publish_led_panel_state(self):
        msg = LedStateArray()
        msg.led_states = self.states_
        self.led_panel_state_pub_.publish(msg)

    def callback_set_led(self, request: SetLedState.Request, response: SetLedState.Response):
        led_number = request.led_number
        state = request.state

        if led_number < 0 or led_number >= len(self.states_):
            response.success = False
            response.message = "Invalid LED index."
        else:
            self.states_[led_number] = state
            response.success = True
            response.message = f"LED {led_number} state has been set to {self.states_[led_number]}."

        return response


def main(args=None):
    rclpy.init(args=args)
    node = LEDPanelNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
