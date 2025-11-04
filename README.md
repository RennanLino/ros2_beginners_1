# ROS2 Humble Course Project

This repository contains a course project designed to practice core ROS2 Humble concepts: creating nodes, topics, services, custom interfaces, parameters, YAML configuration, and launch files. It culminates in a small application called `turtlesim_catch`, which integrates all these concepts.

The code is split into several packages:
- `my_py_pkg`: basic rclpy nodes demonstrating publishers/subscribers, services, timers, parameters, logging, and simple composition.
- `my_robot_interfaces`: custom message and service definitions used by other packages.
- `my_robot_bringup`: launch files and YAML parameter configurations to run apps.
- `turtlesim_catch`: final project that uses `turtlesim` with two custom nodes to spawn turtles and make the master turtle catch them.


## Prerequisites
- ROS2 Humble installed
- Python 3.10+
- Colcon

Typical workspace layout assumed:
```
~/ros2_ws
 ├── src/   ← this repository lives here
 └── ...
```

Build and source:
```bash
cd ~/ros2_ws
colcon build
source install/setup.bash
```


## Learned ROS2 Concepts, with code references

### 1) Nodes (rclpy)
- Create nodes by subclassing `rclpy.node.Node`.
- Examples in `my_py_pkg`:
  - `my_py_pkg/my_py_pkg/number_publisher.py` → class `NumberPublisherNode`
  - `my_py_pkg/my_py_pkg/robot_news_station.py` → publisher node example
  - `my_py_pkg/my_py_pkg/smartphone.py` → subscriber node example
  - `my_py_pkg/my_py_pkg/add_two_ints_server.py` and `add_two_ints_client.py` → service server/client nodes
  - Other examples: `hardware_status_publisher.py`, `battery.py`, `led_panel.py`, `number_counter.py`, `my_first_node.py`, `template_node.py`

Key patterns:
```python
import rclpy
from rclpy.node import Node

class MyNode(Node):
    def __init__(self):
        super().__init__("my_node_name")

rclpy.init()
node = MyNode()
rclpy.spin(node)
rclpy.shutdown()
```


### 2) Topics: Publishers and Subscribers
- Create publishers/subscribers with message types (e.g., `example_interfaces/msg/Int64`).
- `number_publisher.py` publishes on topic `number` at a configurable rate.
- `number_counter.py` (and similar) subscribes to `number` to process messages.

Publisher example (from `number_publisher.py`):
```python
self.number_publisher_ = self.create_publisher(Int64, "number", 10)
self.timer_ = self.create_timer(self.timer_period_, self.publish_number)
```

Subscriber examples are in `smartphone.py`, `number_counter.py`, etc.


### 3) Services: Servers and Clients
- Service server/client patterns are shown in `my_py_pkg`:
  - Server: `my_py_pkg/my_py_pkg/add_two_ints_server.py`
  - Client: `my_py_pkg/my_py_pkg/add_two_ints_client.py` (and `add_two_ints_client_no_oop.py`)
- In the final project, services are also used:
  - Custom service `my_robot_interfaces/srv/CatchTurtle.srv`
  - Clients/servers in `turtlesim_catch` (`turtle_spawner.py` provides `catch_turtle` service; `turtle_controller.py` calls it).

Typical server pattern:
```python
self.srv = self.create_service(MySrv, "service_name", self.callback)
```

Typical client pattern:
```python
self.client = self.create_client(MySrv, "service_name")
future = self.client.call_async(request)
```


### 4) Parameters and YAML configuration
- Declare and use parameters in nodes:
  - `number_publisher.py` declares `number` and `timer_period` and supports runtime updates via parameter callbacks.
  - `turtlesim_catch` nodes declare and read parameters:
    - `turtle_controller.py`: `catch_closest_turtle_first`
    - `turtle_spawner.py`: `max_turtles`, `spawn_period`
- YAML files in `my_robot_bringup/config/` provide initial parameter values at launch:
  - `turtlesim_catch.yaml` configures controller and spawner
  - `number_params.yaml`, `robot_news_params.yaml`, `led_params.yaml` demonstrate parameters for other apps

Example (`my_robot_bringup/config/turtlesim_catch.yaml`):
```yaml
controller:
  ros__parameters:
    catch_closest_turtle_first: True

spawner:
  ros__parameters:
    max_turtles: 10
    spawn_period: 0.5
```

Parameter use (from `number_publisher.py`):
```python
self.declare_parameter("number", 2)
self.declare_parameter("timer_period", 1.0)
self.number_ = self.get_parameter("number").value
self.timer_period_ = self.get_parameter("timer_period").value
```


### 5) Custom interfaces (messages and services)
Defined in `my_robot_interfaces/`:
- Messages:
  - `msg/HardwareStatus.msg`
  - `msg/LedStateArray.msg`
  - `msg/Turtle.msg` (fields: turtle name and position)
  - `msg/TurtleArray.msg` (array of `Turtle`)
- Services:
  - `srv/CatchTurtle.srv` (request: turtle name; response: success flag)
  - `srv/ComputeRectangleArea.srv`
  - `srv/SetLedState.srv`

These custom interfaces are used by `turtlesim_catch` to communicate spawned turtles and to request catching one.


### 6) Launch files
Launch files in `my_robot_bringup/launch/` demonstrate starting multiple nodes and loading parameters:
- `robot_news.launch.xml` → starts a publisher and a subscriber app with parameters from `config/robot_news_params.yaml`.
- `number_app.launch.xml` → starts number publisher/counter with `config/number_params.yaml`.
- `turtlesim_catch.launch.xml` → starts `turtlesim`, the controller and the spawner, wiring `config/turtlesim_catch.yaml`.

Example (`my_robot_bringup/launch/turtlesim_catch.launch.xml`):
```xml
<launch>
    <node pkg="turtlesim" exec="turtlesim_node">
        <param from="$(find-pkg-share my_robot_bringup)/config/turtlesim_catch.yaml" />
    </node>
    <node pkg="turtlesim_catch" exec="controller">
        <param from="$(find-pkg-share my_robot_bringup)/config/turtlesim_catch.yaml" />
    </node>
    <node pkg="turtlesim_catch" exec="spawner">
        <param from="$(find-pkg-share my_robot_bringup)/config/turtlesim_catch.yaml" />
    </node>
</launch>
```


### 7) Timers, logging, and node structure
- Timers drive periodic actions, e.g., publishing and control loops (`create_timer`).
- Logging via `self.get_logger().info()/warn()` appears throughout the code.
- Clean node main function pattern:
```python
def main(args=None):
    rclpy.init(args=args)
    node = MyNode()
    rclpy.spin(node)
    rclpy.shutdown()
```


## Package-by-package overview

### my_py_pkg
Educational examples for topics and services with parameters.
- Publishers/Subscribers: `robot_news_station.py`, `smartphone.py`, `number_publisher.py`, `number_counter.py`.
- Services: `add_two_ints_server.py`, `add_two_ints_client.py`, `add_two_ints_client_no_oop.py`.
- Simulated devices: `hardware_status_publisher.py`, `battery.py`, `led_panel.py`.
- Templates and starters: `my_first_node.py`, `template_node.py`.
- Packaging: `my_py_pkg/package.xml`, `setup.py`, and `setup.cfg` define the Python package and entry points.

How to run typical demos (after building and sourcing):
```bash
# Number demo
ros2 run my_py_pkg number_publisher
ros2 run my_py_pkg number_counter

# Add two ints service demo
ros2 run my_py_pkg add_two_ints_server
ros2 run my_py_pkg add_two_ints_client
```

Parameters via YAML (example):
```bash
ros2 launch my_robot_bringup number_app.launch.xml
```


### my_robot_interfaces
Defines custom messages and services used across the project.
- Messages: `HardwareStatus.msg`, `LedStateArray.msg`, `Turtle.msg`, `TurtleArray.msg`
- Services: `CatchTurtle.srv`, `ComputeRectangleArea.srv`, `SetLedState.srv`
- Build/registration handled by `my_robot_interfaces/CMakeLists.txt` and `package.xml`.

After building, interfaces are visible with standard introspection tools:
```bash
ros2 interface show my_robot_interfaces/msg/Turtle
ros2 interface show my_robot_interfaces/srv/CatchTurtle
```


### my_robot_bringup
Holds launch files and YAML parameter sets to start composed applications.
- Launches: `robot_news.launch.xml`, `number_app.launch.xml`, `turtlesim_catch.launch.xml`
- Configs: `robot_news_params.yaml`, `number_params.yaml`, `led_params.yaml`, `turtlesim_catch.yaml`
- `package.xml` lists dependencies so everything can be launched together.

Run examples:
```bash
ros2 launch my_robot_bringup robot_news.launch.xml
ros2 launch my_robot_bringup number_app.launch.xml
```


## Final Project: turtlesim_catch
A small app combining topics, services, parameters, and launch files with `turtlesim`.

Goal: Use the first (master) turtle spawned by `turtlesim` (`turtle1`) to automatically approach and "catch" all other turtles spawned by a spawner node. A turtle is considered caught when the master turtle gets sufficiently close; then the spawner removes it.

### Architecture
- Nodes:
  1) `turtle_spawner.py` (class `TurtleSpawnerNode`)
     - Periodically spawns turtles using `turtlesim/srv/Spawn`.
     - Publishes a custom topic `alive_turtles` of type `my_robot_interfaces/msg/TurtleArray` with the list of currently spawned turtles (name + position).
     - Offers a custom service `catch_turtle` of type `my_robot_interfaces/srv/CatchTurtle` to remove a turtle when told its name. Internally calls `turtlesim/srv/Kill`.
     - Parameters:
       - `max_turtles` (int): cap on how many turtles exist simultaneously.
       - `spawn_period` (float seconds): how often to try spawning a new turtle.

  2) `turtle_controller.py` (class `TurtleControllerNode`)
     - Subscribes to `turtle1/pose` (`turtlesim/msg/Pose`) and to the custom topic `alive_turtles`.
     - Chooses a target to chase:
       - If `catch_closest_turtle_first` is `True`, picks the closest turtle to `turtle1`.
       - Otherwise, selects the first reported turtle.
     - Implements a control loop (timer) that publishes `geometry_msgs/msg/Twist` to `turtle1/cmd_vel` to steer toward the target.
     - When close enough, calls the `catch_turtle` service to remove the turtle.
     - Parameter:
       - `catch_closest_turtle_first` (bool)

- Topics:
  - `alive_turtles` (pub by spawner; sub by controller)
  - `turtle1/pose` (pub by turtlesim; sub by controller)
  - `turtle1/cmd_vel` (pub by controller; sub by turtlesim)

- Services:
  - `catch_turtle` (srv: `my_robot_interfaces/srv/CatchTurtle`) — server on spawner; client on controller
  - `spawn` and `kill` (from `turtlesim`) — clients inside spawner

- Parameters (from YAML): see `my_robot_bringup/config/turtlesim_catch.yaml`.

### Launching the app
Use the bringup package which starts `turtlesim` and both nodes with parameters:
```bash
ros2 launch my_robot_bringup turtlesim_catch.launch.xml
```
This loads `config/turtlesim_catch.yaml` for `turtlesim` and for the two custom nodes.

### Key files
- Spawner: `turtlesim_catch/turtlesim_catch/turtle_spawner.py`
- Controller: `turtlesim_catch/turtlesim_catch/turtle_controller.py`
- Parameters: `my_robot_bringup/config/turtlesim_catch.yaml`
- Launch: `my_robot_bringup/launch/turtlesim_catch.launch.xml`
- Interfaces: `my_robot_interfaces/msg/Turtle*.msg`, `my_robot_interfaces/srv/CatchTurtle.srv`

### Selected logic snippets
- Choosing closest target (controller):
```python
target_turtle = min(
    msg.turtles,
    key=lambda t: (abs(t.x - self.current_pose.x) ** 2 + abs(t.y - self.current_pose.y) ** 2) ** 0.5
)
```

- Spawning and publishing alive turtles (spawner):
```python
request = Spawn.Request()
request.x = random.uniform(0.0, 10)
request.y = random.uniform(0.0, 10)
request.theta = random.uniform(0.0, 2 * math.pi)
# after spawn returns, append to list and publish TurtleArray
```


## How this project ties concepts together
- Custom interfaces enable clear contracts between nodes (`Turtle`, `TurtleArray`, `CatchTurtle`).
- Topics decouple perception (spawner publishes positions) from control (controller steers the master turtle).
- Services provide synchronous actions (catching/removing a turtle) when conditions are met.
- Parameters and YAML enable tuning behavior without code changes.
- Launch files glue everything into a runnable application.


## Useful ROS2 CLI commands
```bash
# Introspection
ros2 topic list
ros2 service list
ros2 interface list
ros2 param list

# Echo messages
ros2 topic echo /alive_turtles

# Call the custom service
ros2 service call /catch_turtle my_robot_interfaces/srv/CatchTurtle "{name: 'turtle2'}"
```


## License
This project is for educational purposes. See individual package licenses or add one if needed.
