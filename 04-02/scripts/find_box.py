import rclpy
from rclpy.node import Node
import cv2
from cv_bridge import CvBridge
from sensor_msgs.msg import Image, CameraInfo

CAM_X, CAM_Y, CAM_Z = 0.25, 0.0, 0.6   # 카메라 위치 (base 기준)
BOX_TOP = 0.04                          # 상자 윗면 높이


class FindBox(Node):
    def __init__(self):
        super().__init__('find_box')
        self.bridge = CvBridge()
        self.k = None
        self.create_subscription(CameraInfo, '/camera/camera_info', self.on_info, 10)
        self.create_subscription(Image, '/camera/image', self.on_image, 10)

    def on_info(self, msg):
        self.k = msg.k                  # [fx, 0, cx, 0, fy, cy, 0, 0, 1]

    def on_image(self, msg):
        if self.k is None:
            return
        fx, cx, fy, cy = self.k[0], self.k[2], self.k[4], self.k[5]
        hsv = cv2.cvtColor(self.bridge.imgmsg_to_cv2(msg, 'bgr8'), cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, (0, 120, 70), (8, 255, 255)) | \
               cv2.inRange(hsv, (172, 120, 70), (180, 255, 255))
        m = cv2.moments(mask)
        if m['m00'] == 0:
            self.get_logger().info('빨간 상자 없음', throttle_duration_sec=2.0)
            return
        u, v = m['m10'] / m['m00'], m['m01'] / m['m00']   # 상자 중심 픽셀
        z = CAM_Z - BOX_TOP                                # ①
        x = CAM_X - (v - cy) * z / fy                      # ②
        y = CAM_Y - (u - cx) * z / fx                      # ③
        self.get_logger().info(f'픽셀 ({u:.0f}, {v:.0f}) → base 기준 ({x:.3f}, {y:.3f})',
                               throttle_duration_sec=1.0)


def main():
    rclpy.init()
    try:
        rclpy.spin(FindBox())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
