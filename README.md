# DayRos — TurtleBot3 EKF Localization Workspace

A ROS 2 (Humble) workspace that simulates a TurtleBot3 Burger in Gazebo and runs an Extended Kalman Filter (EKF) for localization using IMU and odometry.

## Packages

| Package | Description |
|---|---|
| `turtlebot_simulations` | Launches Gazebo world and spawns the robot |
| `turtlebot_description` | TurtleBot3 Burger URDF and mesh files |
| `kalman_filter_localization` | EKF node fusing IMU + odometry into a pose estimate |

---

## Prerequisites

- ROS 2 Humble
- Gazebo Classic (gazebo_ros)

```bash
sudo apt install ros-humble-gazebo-ros-pkgs \
                 ros-humble-robot-state-publisher \
                 ros-humble-tf2-ros \
                 ros-humble-teleop-twist-keyboard
```

---

## Build

```bash
cd ~/Documents/<workspace_name>
colcon build
source install/setup.bash
```

---

## Running the Tutorial

### Step 1 — Launch Gazebo Simulation

Starts Gazebo with an empty world and spawns TurtleBot3 Burger:

```bash
ros2 launch turtlebot_simulations world.launch.py
```

Optional arguments:

```bash
ros2 launch turtlebot_simulations world.launch.py x:=1.0 y:=0.0 yaw:=0.0
```

### Step 2 — Launch the EKF Localization Node

In a new terminal:

```bash
source ~/Documents/<workspace_name>/install/setup.bash
ros2 launch kalman_filter_localization ekf.launch.py
```

This starts:
- `ekf_localization_node` — fuses `/imu` + `/odom` and publishes `/ekf_localization/current_pose`
- Static TF `base_link → imu_link`
- Static TF `map → odom`

### Step 3 — Set the Initial Pose

The EKF requires an initial pose before it starts estimating. In a new terminal:

```bash
source ~/Documents/DayRos/install/setup.bash
ros2 topic pub /ekf_localization/initial_pose geometry_msgs/msg/PoseStamped \
  '{header: {frame_id: "map"}, pose: {position: {x: 0.0, y: 0.0, z: 0.0}, orientation: {w: 1.0}}}' \
  --once
```

### Step 4 — Drive the Robot

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Use the keyboard to move the robot. The EKF will track its pose in real time.

### Step 5 — Visualize in RViz2

```bash
rviz2 -d src/kalman_filter_localization/config/ekfl_demo.rviz
```

Add the following displays:

| Display Type | Topic | Notes |
|---|---|---|
| RobotModel | `/robot_description` | Shows TurtleBot3 mesh |
| Pose | `/ekf_localization/current_pose` | Green arrow — EKF fused estimate |
| Odometry | `/odom` | Raw wheel odometry |
| LaserScan | `/scan` | LiDAR data |
| TF | — | Shows all coordinate frames |

Set **Fixed Frame** to `map`.

---

## Topics Reference

| Topic | Type | Direction |
|---|---|---|
| `/imu` | `sensor_msgs/Imu` | Gazebo → EKF (predict step) |
| `/odom` | `nav_msgs/Odometry` | Gazebo → EKF (update step) |
| `/ekf_localization/current_pose` | `geometry_msgs/PoseStamped` | EKF output |
| `/ekf_localization/initial_pose` | `geometry_msgs/PoseStamped` | Required to start EKF |
| `/cmd_vel` | `geometry_msgs/Twist` | Teleop → robot |
| `/scan` | `sensor_msgs/LaserScan` | LiDAR output |

---

## EKF Parameters

Edit [`kalman_filter_localization/param/ekf.yaml`](kalman_filter_localization/param/ekf.yaml) to tune the filter:

| Parameter | Default | Description |
|---|---|---|
| `use_odom` | `true` | Use odometry as measurement |
| `use_gnss` | `false` | Use GNSS pose as measurement |
| `var_imu_w` | `0.01` | IMU angular velocity noise variance |
| `var_imu_acc` | `0.01` | IMU linear acceleration noise variance |
| `var_odom_xyz` | `0.2` | Odometry position noise variance |
| `pub_period` | `10` | Pose publish period [ms] |
