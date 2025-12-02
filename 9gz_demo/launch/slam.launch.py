#/home/you/ros2_ws/src/gz_demo/launch/slam.launch.py
import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import IncludeLaunchDescription

def generate_launch_description():
    pkg_ros_gz_sim_demos = get_package_share_directory('ros_gz_sim_demos')

    gazebo_launch = ExecuteProcess(
        cmd=[
            'gz',
            'sim', '-r',
            os.path.join(
                pkg_ros_gz_sim_demos,
                'models',
                '/home/you/ros2_ws/src/materials2/turtlebot_world.sdf'
            )
        ]
    )
    
    lidar_topic = "/scan"
    odom_topic  = "/odom"
    cmdvel_topic= "/cmd_vel"

    bridge_args = [#{토픽 이름}@ros2메시지형식@r가제보 메지시 형식
        f"{cmdvel_topic}@geometry_msgs/msg/Twist@gz.msgs.Twist",
        f"{odom_topic}@nav_msgs/msg/Odometry@gz.msgs.Odometry",
        f"{lidar_topic}@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan",
        "/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock",
        "/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V"
    ]

    bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=bridge_args,
        output="screen"
    )

    turtlebot_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('turtlebot3_bringup'),
                'launch',
                'robot.launch.py'
            )
        ),
        launch_arguments={
            'use_sim_time': 'true'
        }.items()
    )

    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('nav2_bringup'),
                'launch',
                'navigation_launch.py'
            )
        ),
        launch_arguments={
            'use_sim_time': 'true'
        }.items()
    )

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('slam_toolbox'),
                'launch',
                'online_async_launch.py'
            )
        ),
        launch_arguments={
            'use_sim_time': 'true'
        }.items()
    )

    rviz_node = Node(
            package='rviz2',
            executable='rviz2'
        )


    return LaunchDescription([

        gazebo_launch,

        bridge_node,

        turtlebot_launch,

        nav2_launch,

        slam_launch,

        rviz_node
    ])