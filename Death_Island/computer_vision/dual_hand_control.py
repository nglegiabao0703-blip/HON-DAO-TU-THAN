
import cv2
import pygame
import mediapipe as mp
import time

from pathlib import Path
from .gesture_filter import GestureFilter


ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "models" / "gesture_recognizer.task"

MIN_CONFIDENCE = 0.60

# Đổi thành True nếu camera nhận ngược tay trái/phải
SWAP_HANDS = True

GESTURE_ACTIONS = {
    "Closed_Fist": "ATTACK",
    "Open_Palm": "ENERGY SHIELD",
    "Victory": "SHOCKWAVE",
    "Pointing_Up": "TIME SLOW",
    "ILoveYou": "ULTIMATE",
    "Thumb_Up": "CRAFT"
}

ACTION_NAMES = {
    "IDLE": "Chờ cử chỉ",
    "ATTACK": "Tấn công",
    "ENERGY SHIELD": "Khiên năng lượng",
    "SHOCKWAVE": "Xung kích",
    "TIME SLOW": "Làm chậm thời gian",
    "ULTIMATE": "Bão năng lượng",
    "CRAFT": "Chế tạo"
}

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


class DualHandControl:

    def __init__(self):

        options = mp.tasks.vision.GestureRecognizerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(MODEL_PATH)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.recognizer = (
            mp.tasks.vision.GestureRecognizer
            .create_from_options(options)
        )

        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():

            self.cap.release()
            self.recognizer.close()

            raise RuntimeError("Không thể mở camera!")

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.gesture_filter = GestureFilter()

        self.direction = pygame.Vector2(0, 0)

        self.action = "IDLE"
        self.triggered_action = None
        self.confidence = 0

        self.left_found = False
        self.right_found = False

        self.preview = None
        self.status = "Đứng yên"

        self.last_timestamp = -1

        self.deadzone_x = 0.07
        self.deadzone_y = 0.09

        self.center_x = 0.5
        self.center_y = 0.5

        self.left_palm = None
        
        self.heal_requested = False
        self.heal_latched = False
        
        self.craft_requested = False
        self.craft_latched = False

        print("Đã bật điều khiển hai bàn tay")


    # =================================
    # VẼ CÁC KHỚP BÀN TAY
    # =================================

    def draw_hand(self, frame, landmarks, label, color):

        height, width = frame.shape[:2]

        points = [
            (int(p.x * width), int(p.y * height))
            for p in landmarks
        ]

        for a, b in HAND_CONNECTIONS:

            cv2.line(
                frame,
                points[a],
                points[b],
                color,
                2
            )

        for point in points:

            cv2.circle(
                frame,
                point,
                4,
                (0, 0, 255),
                -1
            )

        cv2.putText(
            frame,
            label,
            (points[0][0], points[0][1] + 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )


    # =================================
    # TAY TRÁI ĐIỀU KHIỂN DI CHUYỂN
    # =================================

    
    def calibrate(self):

        if not self.left_found or self.left_palm is None:
            print("Hãy đưa tay trái vào camera!")
            return

        self.center_x, self.center_y = self.left_palm

        self.direction = pygame.Vector2(0, 0)

        print("Đã hiệu chỉnh vị trí tay trái!")




    def calculate_direction(self, landmarks):

        palm_ids = [0, 5, 9, 13, 17]

        hand_x = sum(
            landmarks[i].x for i in palm_ids
        ) / len(palm_ids)

        hand_y = sum(
            landmarks[i].y for i in palm_ids
        ) / len(palm_ids)

        self.left_palm = (hand_x, hand_y)

        dx = hand_x - self.center_x
        dy = hand_y - self.center_y
        direction = pygame.Vector2(0, 0)

        if dx < -self.deadzone_x:
            direction.x = -1

        elif dx > self.deadzone_x:
            direction.x = 1

        if dy < -self.deadzone_y:
            direction.y = -1

        elif dy > self.deadzone_y:
            direction.y = 1

        if direction.length_squared() > 0:

            direction = direction.normalize()

        return direction, hand_x, hand_y


    # =================================
    # CẬP NHẬT CAMERA VÀ AI
    # =================================

    # Nhan dien hoi mau bang tay trai
    def update_left_heal(self, result):

        for handedness, gestures in zip(
            result.handedness,
            result.gestures
        ):

            if not handedness or not gestures:
                continue

            hand_name = handedness[0].category_name

            if SWAP_HANDS:
                hand_name = (
                    "Left" if hand_name == "Right"
                    else "Right"
                )

            if hand_name != "Left":
                continue

            gesture = gestures[0]

            if gesture.score < MIN_CONFIDENCE:
                continue

            # Gio ngon cai de hoi mau
            if gesture.category_name == "Thumb_Up":

                if not self.heal_latched:

                    self.heal_requested = True
                    self.heal_latched = True

            # Mo ban tay de co the hoi mau tiep
            elif gesture.category_name == "Open_Palm":

                self.heal_latched = False

    # Nhan dien che tao bang tay phai
    def update_right_craft(self, result):

        for handedness, gestures in zip(
            result.handedness,
            result.gestures
        ):

            if not handedness or not gestures:
                continue

            hand_name = handedness[0].category_name

            if SWAP_HANDS:
                hand_name = (
                    "Left" if hand_name == "Right"
                    else "Right"
                )

            if hand_name != "Right":
                continue

            gesture = gestures[0]

            if gesture.score < 0.60:
                continue

            if gesture.category_name == "Thumb_Up":

                if not self.craft_latched:

                    self.craft_requested = True
                    self.craft_latched = True

            elif gesture.category_name == "Open_Palm":

                self.craft_latched = False


    def update(self, item_scanner=None):
        self.scan_frame = None
        self.heal_requested = False
        self.craft_requested = False

        self.direction = pygame.Vector2(0, 0)

        self.action = "IDLE"
        self.triggered_action = None
        self.confidence = 0

        self.left_found = False
        self.right_found = False

        self.status = "Đứng yên"

        ret, frame = self.cap.read()

        if not ret:

            self.preview = None
            self.status = "Lỗi camera"
            self.gesture_filter.update("IDLE")

            return self.direction

        # Lật ảnh trước khi nhận diện
        frame = cv2.flip(frame, 1)
        # Che do quet vat pham bang YOLO
        
        if item_scanner is not None:

            self.scan_frame = item_scanner.update(frame)

            rgb = cv2.cvtColor(
                self.scan_frame,
                cv2.COLOR_BGR2RGB
            )

            height, width = rgb.shape[:2]

            surface = pygame.image.frombuffer(
                rgb.tobytes(),
                (width, height),
                "RGB"
            ).copy()

            self.preview = pygame.transform.smoothscale(
                surface,
                (240, 180)
            )

            self.status = "Quét vật phẩm"

            self.gesture_filter.update("IDLE")

            return self.direction


        rgb = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = max(
            self.last_timestamp + 1,
            int(time.monotonic() * 1000)
        )

        self.last_timestamp = timestamp

        result = self.recognizer.recognize_for_video(
            mp_image,
            timestamp
        )
        self.update_left_heal(result)
        self.update_right_craft(result)
        height, width = frame.shape[:2]

       
        # Vùng đứng yên theo vị trí hiệu chỉnh
        cv2.rectangle(
            frame,
            (
                int((self.center_x - self.deadzone_x) * width),
                int((self.center_y - self.deadzone_y) * height)
            ),
            (
                int((self.center_x + self.deadzone_x) * width),
                int((self.center_y + self.deadzone_y) * height)
            ),
            (0, 255, 0),
            2
        )


        for i, landmarks in enumerate(
            result.hand_landmarks
        ):

            if i >= len(result.handedness):
                continue

            if not result.handedness[i]:
                continue

            hand = result.handedness[i][0].category_name

            if SWAP_HANDS:

                hand = (
                    "Right" if hand == "Left"
                    else "Left"
                )

            # TAY TRÁI: DI CHUYỂN
            if hand == "Left":

                self.left_found = True

                self.direction, hand_x, hand_y = (
                    self.calculate_direction(landmarks)
                )

                self.draw_hand(
                    frame,
                    landmarks,
                    "LEFT",
                    (255, 200, 0)
                )

                cv2.circle(
                    frame,
                    (
                        int(hand_x * width),
                        int(hand_y * height)
                    ),
                    10,
                    (0, 255, 255),
                    -1
                )

            # TAY PHẢI: CHIẾN ĐẤU
            elif hand == "Right":

                self.right_found = True

                self.draw_hand(
                    frame,
                    landmarks,
                    "RIGHT",
                    (0, 255, 0)
                )

                if (
                    i < len(result.gestures)
                    and result.gestures[i]
                ):

                    gesture = result.gestures[i][0]

                    self.confidence = gesture.score
                    # Tang do nhay rieng cho danh thuong
                    if gesture.category_name == "Closed_Fist":
                        required_confidence = 0.60
                    else:
                        required_confidence = MIN_CONFIDENCE

                    if self.confidence >= required_confidence:

                        self.action = GESTURE_ACTIONS.get(
                            gesture.category_name,
                            "IDLE"
                        )

                        

        # Lọc cử chỉ tấn công
        # Các kỹ năng khác sẽ tích hợp sau
       
        # Cho phép kích hoạt các kỹ năng chiến đấu
        allowed_actions = (
            "ENERGY SHIELD",
            "SHOCKWAVE",
            "TIME SLOW",
            "ULTIMATE"
        )

        skill_action = (
            self.action
            if self.action in allowed_actions
            else "IDLE"
        )

        self.triggered_action = (
            self.gesture_filter.update(skill_action)
        )

        if self.triggered_action:

            print(
                "Kích hoạt:",
                ACTION_NAMES[self.triggered_action]
            )

        # Trạng thái di chuyển
        directions = []

        if self.direction.y < 0:
            directions.append("Lên")

        elif self.direction.y > 0:
            directions.append("Xuống")

        if self.direction.x < 0:
            directions.append("Trái")

        elif self.direction.x > 0:
            directions.append("Phải")

        if not self.left_found:

            self.status = "Không thấy tay trái"

        elif directions:

            self.status = " - ".join(directions)

        # Chuyển camera sang Pygame
        rgb = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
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


    # =================================
    # HIỂN THỊ CAMERA TRONG GAME
    # =================================

    def draw_preview(self, screen, font):

        x = screen.get_width() - 265
        y = 115

        pygame.draw.rect(
            screen,
            (15, 23, 19),
            (x - 5, y - 5, 250, 280),
            border_radius=6
        )

        if self.preview is not None:

            screen.blit(self.preview, (x, y))

        right_status = (
            ACTION_NAMES[self.action]
            if self.right_found
            else "Không thấy tay"
        )

        cooldown = self.gesture_filter.get_cooldown(
            "ATTACK"
        )

        lines = [
            f"Trái: {self.status}",
            f"Phải: {right_status}",
            f"Độ tin cậy: {self.confidence * 100:.0f}%",
            
        ]

        for i, line in enumerate(lines):

            text = font.render(
                line,
                True,
                (100, 255, 150)
            )

            rect = text.get_rect(
                center=(x + 120, y + 192 + i * 24)
            )

            screen.blit(text, rect)


    # =================================
    # GIẢI PHÓNG CAMERA
    # =================================

    def close(self):

        self.cap.release()
        self.recognizer.close()

        print("Đã tắt điều khiển hai bàn tay")
