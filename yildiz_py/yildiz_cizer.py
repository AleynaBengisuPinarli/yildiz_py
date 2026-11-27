import math
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def normalize_angle(angle: float) -> float:
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


class YildizCizer(Node):
    def __init__(self):
        super().__init__('yildiz_cizer')

        self.declare_parameter('kenar', 4.0)
        self.kenar = float(self.get_parameter('kenar').value)

        self.pose: Pose | None = None
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self._pose_cb, 10)
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.clear_client = self.create_client(Empty, '/clear')

    def _pose_cb(self, msg: Pose):
        self.pose = msg

    def stop(self):
        self.cmd_pub.publish(Twist())

    def wait_for_pose(self):
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    def call_clear(self):
        if not self.clear_client.wait_for_service(timeout_sec=3.0):
            self.get_logger().warn('/clear servisi bulunamadı, atlanıyor.')
            return
        req = Empty.Request()
        future = self.clear_client.call_async(req)
        rclpy.spin_until_future_complete(self, future, timeout_sec=3.0)
        self.get_logger().info('/clear servisi çağrıldı.')

    def go_to_point(self, target_x: float, target_y: float):
        rate_sec = 0.05
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=rate_sec)
            if self.pose is None:
                continue

            dx = target_x - self.pose.x
            dy = target_y - self.pose.y
            dist = math.hypot(dx, dy)

            if dist < 0.05:
                break

            desired_yaw = math.atan2(dy, dx)
            yaw_err = normalize_angle(desired_yaw - self.pose.theta)

            msg = Twist()
            if abs(yaw_err) > 0.25:
                msg.angular.z = max(-1.8, min(1.8, 2.5 * yaw_err))
            else:
                msg.linear.x = max(0.2, min(1.5, 1.2 * dist))
                msg.angular.z = max(-2.0, min(2.0, 2.5 * yaw_err))

            self.cmd_pub.publish(msg)

        self.stop()

    def rotate_to_angle(self, target_yaw: float):
        target_yaw = normalize_angle(target_yaw)
        rate_sec = 0.05
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=rate_sec)
            if self.pose is None:
                continue

            err = normalize_angle(target_yaw - self.pose.theta)
            if abs(err) < 0.015:
                break

            msg = Twist()
            msg.angular.z = max(-1.5, min(1.5, 2.2 * err))
            if abs(msg.angular.z) < 0.25:
                msg.angular.z = 0.25 if err > 0 else -0.25
            self.cmd_pub.publish(msg)

        self.stop()

    def move_forward(self, distance: float):
        self.wait_for_pose()
        start_x = self.pose.x
        start_y = self.pose.y
        rate_sec = 0.05

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=rate_sec)
            if self.pose is None:
                continue

            traveled = math.hypot(self.pose.x - start_x, self.pose.y - start_y)
            remaining = distance - traveled
            if remaining <= 0.02:
                break

            msg = Twist()
            msg.linear.x = max(0.25, min(1.5, 1.0 * remaining + 0.25))
            self.cmd_pub.publish(msg)

        self.stop()

    def turn_left_degrees(self, deg: float):
        self.wait_for_pose()
        target_yaw = normalize_angle(self.pose.theta + math.radians(deg))
        self.rotate_to_angle(target_yaw)

    def run(self):
        self.wait_for_pose()
        self.call_clear()
        time.sleep(0.2)

        self.get_logger().info('(3.0, 3.0) konumuna gidiliyor ve yön 0 derece yapılıyor...')
        self.go_to_point(3.0, 3.0)
        self.rotate_to_angle(0.0)

        self.get_logger().info(f'Yıldız çiziliyor (kenar={self.kenar})...')
        for _ in range(5):
            self.move_forward(self.kenar)
            self.turn_left_degrees(144.0)

        self.stop()
        self.get_logger().info('Yıldız çizimi tamamlandı!')


def main(args=None):
    rclpy.init(args=args)
    node = YildizCizer()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
