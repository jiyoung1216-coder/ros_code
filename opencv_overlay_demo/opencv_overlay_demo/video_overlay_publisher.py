from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from msg_interface_example.srv import OverlayText
from rcl_interfaces.msg import SetParametersResult
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, QoSReliabilityPolicy
from sensor_msgs.msg import Image


class VideoOverlayPublisher(Node):
    """Publish frames from a name-writing video and accept overlay text updates."""

    def __init__(self) -> None:
        super().__init__('video_overlay_publisher')

        self.bridge = CvBridge()
        self.overlay_text: str = ''
        self._cap: Optional[cv2.VideoCapture] = None
        self._blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)

        default_video = str(Path.home() / 'ros2_ws' / 'src' / 'opencv_overlay_demo' / 'media' / 'name_overlay.mp4')
        self.declare_parameter('video_path', default_video)
        self.declare_parameter('topic_name', 'name_overlay/image')
        self.declare_parameter('publish_fps', 15.0)
        self.declare_parameter('loop_video', True)
        self.declare_parameter('initial_text', 'Hello ROS2')
        self.declare_parameter('text_position', [30, 60])
        self.declare_parameter('text_color_bgr', [0, 255, 0])
        self.declare_parameter('text_scale', 1.4)
        self.declare_parameter('text_thickness', 3)
        self.declare_parameter('frame_id', 'camera')

        self.add_on_set_parameters_callback(self._on_parameter_update)

        self.overlay_text = self.get_parameter('initial_text').get_parameter_value().string_value
        self.text_position = self._pair_from_param('text_position', (30, 60))
        self.text_color = self._color_from_param('text_color_bgr', (0, 255, 0))
        self.text_scale = float(self.get_parameter('text_scale').value)
        self.text_thickness = int(self.get_parameter('text_thickness').value)
        self.frame_id = self.get_parameter('frame_id').get_parameter_value().string_value

        video_path = self.get_parameter('video_path').get_parameter_value().string_value
        self._open_video(video_path)

        qos = QoSProfile(depth=10)
        qos.reliability = QoSReliabilityPolicy.BEST_EFFORT
        topic_name = self.get_parameter('topic_name').get_parameter_value().string_value
        self.publisher = self.create_publisher(Image, topic_name, qos)

        fps = float(self.get_parameter('publish_fps').value)
        period = 1.0 / fps if fps > 0.0 else 0.066
        self.timer = self.create_timer(period, self._on_timer)

        self.service = self.create_service(OverlayText, 'overlay_text', self._handle_service)
        self.get_logger().info(f'Publishing video frames on {topic_name}')

    def _open_video(self, video_path: str) -> None:
        if not video_path:
            self.get_logger().warn('Empty video path supplied. Using blank frames until updated.')
            return
        video_file = Path(video_path).expanduser()
        if not video_file.exists():
            self.get_logger().warn(
                f'Video file {video_file} not found. Using blank frames until a valid file is provided.'
            )
            return

        self._cap = cv2.VideoCapture(str(video_file))
        if not self._cap.isOpened():
            self.get_logger().error(f'Failed to open video file: {video_file}. Falling back to blank frames.')
            self._cap = None
        else:
            width = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH) or self._blank_frame.shape[1])
            height = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or self._blank_frame.shape[0])
            self._blank_frame = np.zeros((height, width, 3), dtype=np.uint8)
            self.get_logger().info(f'Loaded video {video_file} ({width}x{height})')

    def _pair_from_param(self, name: str, default: Tuple[int, int]) -> Tuple[int, int]:
        parameter = self.get_parameter(name).get_parameter_value()
        values = list(parameter.integer_array_value) or []
        if len(values) != 2:
            self.get_logger().warn(f'Parameter {name} must contain exactly two integers. Using default {default}.')
            return default
        return int(values[0]), int(values[1])

    def _color_from_param(self, name: str, default: Tuple[int, int, int]) -> Tuple[int, int, int]:
        parameter = self.get_parameter(name).get_parameter_value()
        values = list(parameter.integer_array_value) or []
        if len(values) != 3:
            self.get_logger().warn(f'Parameter {name} must contain exactly three integers. Using default {default}.')
            return default
        return int(values[0]), int(values[1]), int(values[2])

    @staticmethod
    def _as_int_list(value: object) -> list[int]:
        if isinstance(value, (list, tuple)):
            try:
                return [int(v) for v in value]
            except (TypeError, ValueError):
                return []
        return []

    def _next_frame(self) -> np.ndarray:
        if self._cap is not None:
            ok, frame = self._cap.read()
            if not ok:
                if self.get_parameter('loop_video').value:
                    self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ok, frame = self._cap.read()
                    if not ok:
                        self.get_logger().warn('Loop enabled but frame could not be read. Switching to blank frame.')
                        self._cap.release()
                        self._cap = None
                else:
                    self.get_logger().info('End of video reached. Switching to blank frame.')
                    self._cap.release()
                    self._cap = None
            if ok and frame is not None:
                return frame
        return self._blank_frame.copy()

    def _draw_overlay(self, frame: np.ndarray) -> np.ndarray:
        text = self.overlay_text.strip()
        if not text:
            return frame
        position = (max(5, self.text_position[0]), max(40, self.text_position[1]))
        cv2.putText(
            frame,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            self.text_scale,
            tuple(self.text_color),
            self.text_thickness,
            cv2.LINE_AA,
        )
        return frame

    def _on_timer(self) -> None:
        frame = self._next_frame()
        frame = self._draw_overlay(frame)
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        self.publisher.publish(msg)

    def _handle_service(self, request: OverlayText.Request, response: OverlayText.Response) -> OverlayText.Response:
        new_text = request.text.strip()
        if not new_text:
            response.success = False
            response.status = 'Received empty text. Overlay not updated.'
            return response
        self.overlay_text = new_text
        response.success = True
        response.status = f'Overlay text updated to "{new_text}"'
        self.get_logger().info(response.status)
        return response

    def _on_parameter_update(self, params: list[Parameter]) -> SetParametersResult:
        result = SetParametersResult(successful=True)
        for param in params:
            as_ints = self._as_int_list(param.value)
            if param.name == 'text_position' and len(as_ints) == 2:
                self.text_position = (as_ints[0], as_ints[1])
            elif param.name == 'text_color_bgr' and len(as_ints) == 3:
                self.text_color = (as_ints[0], as_ints[1], as_ints[2])
            elif param.name == 'text_scale':
                self.text_scale = float(param.value)
            elif param.name == 'text_thickness':
                self.text_thickness = int(param.value)
            elif param.name == 'frame_id':
                self.frame_id = str(param.value)
            elif param.name == 'video_path':
                self._open_video(str(param.value))
        return result

    def destroy_node(self) -> bool:
        if self._cap is not None and self._cap.isOpened():
            self._cap.release()
            self._cap = None
        return super().destroy_node()


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = VideoOverlayPublisher()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        node.get_logger().info('Video overlay publisher interrupted.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
