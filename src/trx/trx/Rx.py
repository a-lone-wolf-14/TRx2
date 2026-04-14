import rclpy
import serial
import time
from rclpy.node import Node
from trx_msgs.msg import ThrusterCmd, PwmCmd

PWM_MIN = 1250
PWM_MAX = 1850
PWM_NEUTRAL = 1500
MIX_GAIN = 0.5
FAILSAFE_TIMEOUT = 0.3
SERIAL_PORT = '/dev/ttyACM0'
BAUD = 115200
USE_SERIAL = False


def clamp(val):
    return max(PWM_MIN, min(PWM_MAX, int(round(val))))


class RxNode(Node):
    def __init__(self):
        super().__init__('rx_node')

        self.sub = self.create_subscription(
            ThrusterCmd,
            '/thruster_cmd',
            self.callback,
            10
        )

        self.pub = self.create_publisher(PwmCmd, '/pwm_cmd', 10)
        self.last_rx_time = time.time()
        self.timer = self.create_timer(0.1, self.failsafe_check)

        self.ser = None
        if USE_SERIAL:
            self.ser = serial.Serial(SERIAL_PORT, BAUD, timeout=1)

    def mix_thrusters(self, surge, sway, yaw, heave):
        pwm = [PWM_NEUTRAL] * 8

        pwm[0] = clamp(PWM_NEUTRAL + MIX_GAIN * (surge + sway + yaw))  # FL
        pwm[1] = clamp(PWM_NEUTRAL + MIX_GAIN * (surge - sway - yaw))  # FR
        pwm[2] = clamp(PWM_NEUTRAL + MIX_GAIN * (surge + sway - yaw))  # BL
        pwm[3] = clamp(PWM_NEUTRAL + MIX_GAIN * (surge - sway + yaw))  # BR

        for i in range(4, 8):
            pwm[i] = clamp(PWM_NEUTRAL + heave)

        return pwm

    def send_serial(self, pwm):
        if self.ser:
            out = '<' + ','.join(map(str, pwm)) + '>'
            self.ser.write(out.encode())

    def publish_pwm(self, pwm):
        msg = PwmCmd()
        msg.fl, msg.fr, msg.bl, msg.br, msg.h1, msg.h2, msg.h3, msg.h4 = pwm
        self.pub.publish(msg)

    def callback(self, msg):
        pwm = self.mix_thrusters(msg.surge, msg.sway, msg.yaw, msg.heave)
        self.publish_pwm(pwm)
        self.send_serial(pwm)
        self.last_rx_time = time.time()

    def failsafe_check(self):
        if time.time() - self.last_rx_time > FAILSAFE_TIMEOUT:
            neutral = [PWM_NEUTRAL] * 8
            self.publish_pwm(neutral)
            self.send_serial(neutral)


def main(args=None):
    rclpy.init(args=args)
    node = RxNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node.ser:
            node.ser.close()
        node.destroy_node()
        rclpy.shutdown()