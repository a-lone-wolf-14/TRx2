import pygame
import yaml
import os
import rclpy
from rclpy.node import Node
from trx_msgs.msg import ThrusterCmd

from ament_index_python.packages import get_package_share_directory

CONFIG_PATH = os.path.join(get_package_share_directory('trx'), 'config', 'controller_config.yaml')

SURGE_SCALE = 300
SWAY_SCALE = 250
YAW_SCALE = 200
HEAVE_SCALE = 280
SEND_RATE = 0.02

def deadzone(val, dz=0.05):
    return 0.0 if abs(val) < dz else val

class TxNode(Node):
    def __init__(self):
        super().__init__('tx_node')
        self.pub = self.create_publisher(ThrusterCmd, '/thruster_cmd', 10)
        self.timer = self.create_timer(SEND_RATE, self.loop)

        with open(CONFIG_PATH, 'r') as f:
            self.map = yaml.safe_load(f)

        pygame.init()
        pygame.joystick.init()

        if pygame.joystick.get_count() == 0:
            raise RuntimeError('No joystick detected')

        self.joy = pygame.joystick.Joystick(0)
        self.joy.init()
        self.get_logger().info(f"Connected: {self.joy.get_name()}")

    def get_mapped_axis(self, name):
        cfg = self.map[name]
        raw = self.joy.get_axis(cfg['axis'])
        return raw * cfg['sign']

    def loop(self):
        pygame.event.pump()

        lx = deadzone(self.get_mapped_axis('lx'))
        ly = deadzone(self.get_mapped_axis('ly'))
        rx = deadzone(self.get_mapped_axis('rx'))
        ry = deadzone(self.get_mapped_axis('ry'))

        msg = ThrusterCmd()
        msg.stamp = self.get_clock().now().to_msg()
        msg.surge = float(-(ly ** 3) * SURGE_SCALE)
        msg.sway = float((lx ** 3) * SWAY_SCALE)
        msg.yaw = float((rx ** 3) * YAW_SCALE)
        msg.heave = float(-(ry ** 3) * HEAVE_SCALE)

        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = TxNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        pygame.quit()
        node.destroy_node()
        rclpy.shutdown()