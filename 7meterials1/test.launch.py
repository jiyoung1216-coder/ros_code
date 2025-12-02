import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node

def generate_launch_description():
    pkg_ros_gz_sim_demos = get_package_share_directory('ros_gz_sim_demos')
    return LaunchDescription([
        # Launch gazebo
        ExecuteProcess(
            cmd=[
                'gz', 'sim', '-r',
                os.path.join(
                    pkg_ros_gz_sim_demos,
                    'models',
                    'moving_robot.sdf'
                )
            ]
        ),
        # Launch a bridge to forward tf and joint states to ros2
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            arguments=[
                '/lidar@'
                'sensor_msgs/msg/LaserScan@gz.msgs.LaserScan'
            ],
            remappings=[
                ('/lidar', '/scan')
            ]
        ),
        # Launch rviz
        Node(
            package='rviz2',
            executable='rviz2'
        )
    ])