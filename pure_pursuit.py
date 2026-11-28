import math

import numpy as np
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from ackermann_msgs.msg import AckermannDriveStamped


class PurePursuit(Node):
    def __init__(self):
        super().__init__('pure_pursuit')
        self.declare_parameter('waypoints', '/sim_ws/src/ftg_racer/waypoints/track.csv')
        self.declare_parameter('odom_topic', '/ego_racecar/odom')
        self.declare_parameter('wheelbase', 0.3302)
        self.declare_parameter('lookahead_min', 0.8)
        self.declare_parameter('lookahead_gain', 0.3)
        self.declare_parameter('speed', 2.0)
        self.declare_parameter('min_speed', 0.8)
        self.declare_parameter('max_steering_angle', 0.4189)

        self.xy = self.load_waypoints(self.get_parameter('waypoints').value)
        self.get_logger().info(f'Loaded {len(self.xy)} waypoints')
        self.count = 0

        self.create_subscription(
            Odometry, self.get_parameter('odom_topic').value, self.on_odom, 10)
        self.pub = self.create_publisher(AckermannDriveStamped, '/drive', 10)

    def load_waypoints(self, path):
        pts = []
        with open(path) as f:
            for line in f:
                parts = line.strip().replace(';', ',').split(',')
                try:
                    vals = [float(q) for q in parts]
                except ValueError:
                    continue
                if len(vals) >= 2:
                    pts.append(vals[:2])
        return np.array(pts)

    def on_odom(self, msg: Odometry):
        p = self.get_parameter
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))
        v = math.hypot(msg.twist.twist.linear.x, msg.twist.twist.linear.y)

        ld = p('lookahead_min').value + p('lookahead_gain').value * v

        # nearest waypoint, then the first one at least `ld` ahead (wraps around the loop)
        d = np.hypot(self.xy[:, 0] - x, self.xy[:, 1] - y)
        n = len(self.xy)
        order = (int(np.argmin(d)) + np.arange(n)) % n
        far = np.where(d[order] >= ld)[0]
        j = order[far[0]] if len(far) else order[-1]

        # target point in the car frame
        dx, dy = self.xy[j, 0] - x, self.xy[j, 1] - y
        local_y = -math.sin(yaw) * dx + math.cos(yaw) * dy
        dist = max(math.hypot(dx, dy), 1e-3)

        curvature = 2.0 * local_y / (dist ** 2)
        limit = p('max_steering_angle').value
        steer = float(np.clip(math.atan(p('wheelbase').value * curvature), -limit, limit))

        # slow down as steering increases
        speed = max(p('min_speed').value,
                    p('speed').value * (1.0 - 0.6 * abs(steer) / limit))

        out = AckermannDriveStamped()
        out.header.stamp = self.get_clock().now().to_msg()
        out.drive.speed = float(speed)
        out.drive.steering_angle = steer
        self.pub.publish(out)

        self.count += 1
        if self.count % 25 == 0:
            self.get_logger().info(
                f'x {x:6.1f} y {y:6.1f} v {v:4.1f} target {speed:4.1f} steer {steer:5.2f}')


def main(args=None):
    rclpy.init(args=args)
    node = PurePursuit()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()