from __future__ import annotations

import threading
from typing import Optional

import rclpy
from msg_interface_example.srv import OverlayText
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class OverlayTextClient(Node):
    """Service client that lets the user type overlay text in the terminal."""

    def __init__(self) -> None:
        super().__init__('overlay_text_client')
        self._stop_event = threading.Event()
        self._client = self.create_client(OverlayText, 'overlay_text')

        while not self._client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for overlay_text service...')

        self.get_logger().info('Type text and press enter to update the overlay (Ctrl+C to exit).')
        self._input_thread = threading.Thread(target=self._input_loop, daemon=True)
        self._input_thread.start()

    def _input_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                text = input('overlay_text> ').strip()
            except (EOFError, KeyboardInterrupt):
                self._stop_event.set()
                break
            if not text:
                continue
            if text.lower() in {'exit', 'quit'}:
                self.get_logger().info('Exit command received. Stopping client...')
                self._stop_event.set()
                rclpy.shutdown()
                break
            self._send_request(text)

    def _send_request(self, text: str) -> None:
        request = OverlayText.Request()
        request.text = text
        future = self._client.call_async(request)
        future.add_done_callback(self._handle_response)

    def _handle_response(self, future: rclpy.task.Future) -> None:
        try:
            response = future.result()
        except Exception as exc:  # pylint: disable=broad-except
            self.get_logger().error(f'Service call failed: {exc}')
            return
        if response.success:
            self.get_logger().info(response.status)
        else:
            self.get_logger().warn(response.status)

    def destroy_node(self) -> bool:
        self._stop_event.set()
        return super().destroy_node()


def main(args: Optional[list[str]] = None) -> None:
    rclpy.init(args=args)
    node = OverlayTextClient()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        node.get_logger().info('Overlay text client interrupted.')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
