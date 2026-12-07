import socket
import json

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class UDPJointReceiver(Node):

    def __init__(self):
        super().__init__('udp_joint_receiver')

        # ROS 2 publisher
        self.publisher = self.create_publisher(
            JointState,
            '/joint_states',
            10
        )

        # UDP socket setup
        self.sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )

        self.sock.bind(('0.0.0.0', 5005))
        self.sock.setblocking(False)

        # Joint names must match the URDF
        self.joint_names = [
            'index_mcp', 'index_pip',
            'middle_mcp', 'middle_pip',
            'ring_mcp', 'ring_pip',
            'pinky_mcp', 'pinky_pip',
            'thumb_mcp', 'thumb_pip'
        ]

        # Check for UDP packets every 5 milliseconds
        self.timer = self.create_timer(0.005, self.receive_data)

        self.get_logger().info(
            'UDP receiver listening on port 5005'
        )

    def receive_data(self):

        try:
            data, address = self.sock.recvfrom(4096)

        except BlockingIOError:
            return

        try:
            # Decode incoming JSON
            received = json.loads(data.decode('utf-8'))

            positions = [
                float(received[name])
                for name in self.joint_names
            ]

            # Create JointState message
            msg = JointState()

            msg.header.stamp = self.get_clock().now().to_msg()
            msg.name = self.joint_names
            msg.position = positions

            self.publisher.publish(msg)

        except (ValueError, KeyError, UnicodeDecodeError) as error:
            self.get_logger().warning(
                f'Invalid UDP packet: {error}'
            )

    def destroy_node(self):
        self.sock.close()
        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)

    node = UDPJointReceiver()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
