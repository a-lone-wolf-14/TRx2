import pygame
import yaml
import time
import os

CONFIG_PATH = os.path.expanduser('~/ros2_ws/src/trx/config/controller_config.yaml')

THRESHOLD = 0.5
RELEASE_THRESHOLD = 0.2

CONTROLS = ['lt', 'rt', 'lx', 'ly', 'rx', 'ry']


def get_axes(joy):
    pygame.event.pump()
    return [joy.get_axis(i) for i in range(joy.get_numaxes())]


def wait_for_stable_idle(joy):
    print("Leave controller untouched for 2 seconds...")

    stable = None

    while True:
        vals = get_axes(joy)
        time.sleep(2)

        vals2 = get_axes(joy)

        diffs = [abs(vals[i] - vals2[i]) for i in range(len(vals))]

        if all(d < 0.05 for d in diffs):
            stable = vals2
            print("Idle baseline recorded:", [round(v, 2) for v in stable])
            return stable


def wait_for_release(joy, idle):
    print("Release controller to neutral...")

    while True:
        vals = get_axes(joy)

        diffs = [abs(vals[i] - idle[i]) for i in range(len(vals))]

        if all(d < RELEASE_THRESHOLD for d in diffs):
            time.sleep(0.5)
            return

        time.sleep(0.05)


def wait_for_axis(joy, control, idle):
    print(f"\nMove ONLY {control.upper()} now...")

    while True:
        vals = get_axes(joy)

        diffs = [vals[i] - idle[i] for i in range(len(vals))]

        max_diff = max(diffs, key=lambda x: abs(x))

        if abs(max_diff) > THRESHOLD:
            axis = diffs.index(max_diff)
            sign = 1 if max_diff > 0 else -1

            print(f"Mapped {control}: axis {axis}, sign {sign}")

            wait_for_release(joy, idle)

            return {
                'axis': axis,
                'sign': sign
            }

        time.sleep(0.05)


def main():
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("No joystick found")
        return

    joy = pygame.joystick.Joystick(0)
    joy.init()

    print(f"Controller: {joy.get_name()}")
    print("Follow instructions carefully.")

    idle = wait_for_stable_idle(joy)

    mapping = {}

    for control in CONTROLS:
        mapping[control] = wait_for_axis(joy, control, idle)

    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)

    with open(CONFIG_PATH, 'w') as f:
        yaml.dump(mapping, f)

    print(f"\nSaved mapping to {CONFIG_PATH}")

    pygame.quit()


if __name__ == "__main__":
    main()