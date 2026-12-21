
import cv2
import pygame

from .hand_tracking import HandTracker


class HandMovement:

    def __init__(self):

        self.tracker = HandTracker(max_hands=1)
        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            self.cap.release()
            self.tracker.close()
            raise RuntimeError("Không thể mở camera!")

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Vùng đứng yên ở giữa camera
        self.deadzone_x = 0.13
        self.deadzone_y = 0.15

        self.direction = pygame.Vector2(0, 0)

        self.preview = None
        self.status = "Đang tìm bàn tay"

        print("Đã bật điều khiển bằng bàn tay")


    def update(self):

        self.direction = pygame.Vector2(0, 0)

        ret, frame = self.cap.read()

        if not ret:
            self.preview = None
            self.status = "Không đọc được camera"
            return self.direction

        # Nhận diện trên ảnh gốc
        result = self.tracker.detect(frame)

        # Lật ảnh giống như gương
        frame = cv2.flip(frame, 1)

        height, width = frame.shape[:2]

        # Vẽ vùng đứng yên
        left = int((0.5 - self.deadzone_x) * width)
        right = int((0.5 + self.deadzone_x) * width)

        top = int((0.5 - self.deadzone_y) * height)
        bottom = int((0.5 + self.deadzone_y) * height)

        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )

        self.status = "Không thấy bàn tay"

        if result.hand_landmarks:

            landmarks = result.hand_landmarks[0]

            # Lấy tâm lòng bàn tay
            palm_ids = [0, 5, 9, 13, 17]

            hand_x = sum(
                landmarks[i].x for i in palm_ids
            ) / len(palm_ids)

            hand_y = sum(
                landmarks[i].y for i in palm_ids
            ) / len(palm_ids)

            # Đảo tọa độ ngang theo ảnh gương
            hand_x = 1.0 - hand_x

            dx = hand_x - 0.5
            dy = hand_y - 0.5

            # Điều khiển trái và phải
            if dx < -self.deadzone_x:
                self.direction.x = -1

            elif dx > self.deadzone_x:
                self.direction.x = 1

            # Điều khiển lên và xuống
            if dy < -self.deadzone_y:
                self.direction.y = -1

            elif dy > self.deadzone_y:
                self.direction.y = 1

            # Chuẩn hóa tốc độ di chuyển chéo
            if self.direction.length_squared() > 0:

                self.direction = (
                    self.direction.normalize()
                )

            # Hiển thị trạng thái
            directions = []

            if self.direction.y < 0:
                directions.append("Lên")

            elif self.direction.y > 0:
                directions.append("Xuống")

            if self.direction.x < 0:
                directions.append("Trái")

            elif self.direction.x > 0:
                directions.append("Phải")

            self.status = (
                " - ".join(directions)
                if directions
                else "Đứng yên"
            )

            # Vẽ các khớp bàn tay
            self.tracker.draw(frame, result)

            # Vẽ tâm lòng bàn tay
            px = int(hand_x * (width - 1))
            py = int(hand_y * (height - 1))

            cv2.circle(
                frame,
                (px, py),
                10,
                (0, 255, 255),
                -1
            )

        # Chuyển ảnh OpenCV sang Pygame
        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        surface = pygame.image.frombuffer(
            rgb.tobytes(),
            (width, height),
            "RGB"
        ).copy()

        self.preview = pygame.transform.smoothscale(
            surface,
            (240, 180)
        )

        return self.direction


    def draw_preview(self, screen, font):

        x = screen.get_width() - 260
        y = 115

        pygame.draw.rect(
            screen,
            (15, 23, 19),
            (x - 5, y - 5, 250, 220),
            border_radius=5
        )

        if self.preview is not None:

            screen.blit(
                self.preview,
                (x, y)
            )

        text = font.render(
            self.status,
            True,
            (100, 255, 150)
        )

        rect = text.get_rect(
            center=(x + 120, y + 198)
        )

        screen.blit(text, rect)


    def close(self):

        self.cap.release()
        self.tracker.close()

        print("Đã tắt điều khiển bằng bàn tay")
