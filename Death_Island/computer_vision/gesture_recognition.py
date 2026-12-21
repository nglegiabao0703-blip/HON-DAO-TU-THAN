
import cv2
import mediapipe as mp
import time
from pathlib import Path


# =====================================
# CAU HINH MO HINH AI
# =====================================

ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "models" / "gesture_recognizer.task"

MIN_CONFIDENCE = 0.7


# =====================================
# ANH XA CU CHI SANG HANH DONG GAME
# =====================================

GESTURE_ACTIONS = {
    "Closed_Fist": "ATTACK",
    "Open_Palm": "ENERGY SHIELD",
    "Victory": "SHOCKWAVE",
    "Pointing_Up": "TIME SLOW",
    "ILoveYou": "ULTIMATE",
    "Thumb_Up": "CRAFT"
}

ACTION_COLORS = {
    "ATTACK": (0, 0, 255),
    "ENERGY SHIELD": (255, 200, 0),
    "SHOCKWAVE": (255, 100, 0),
    "TIME SLOW": (255, 0, 255),
    "ULTIMATE": (0, 215, 255),
    "CRAFT": (0, 255, 0)
}


# =====================================
# CAC DUONG NOI BAN TAY
# =====================================

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


# =====================================
# CLASS GESTURE CONTROLLER
# =====================================

class GestureController:

    def __init__(self):

        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"Khong tim thay model: {MODEL_PATH}"
            )

        options = mp.tasks.vision.GestureRecognizerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(MODEL_PATH)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.recognizer = (
            mp.tasks.vision.GestureRecognizer
            .create_from_options(options)
        )

        self.last_timestamp = -1

    # Nhan dien cu chi
    def detect(self, frame):

        rgb_frame = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        timestamp = int(time.monotonic() * 1000)

        timestamp = max(
            timestamp,
            self.last_timestamp + 1
        )

        self.last_timestamp = timestamp

        result = self.recognizer.recognize_for_video(
            mp_image,
            timestamp
        )

        gesture = "None"
        confidence = 0.0
        action = "IDLE"

        if result.gestures and result.gestures[0]:

            category = result.gestures[0][0]

            gesture = category.category_name
            confidence = category.score

            if confidence >= MIN_CONFIDENCE:

                action = GESTURE_ACTIONS.get(
                    gesture,
                    "IDLE"
                )

        return result, gesture, confidence, action

    # Ve 21 diem ban tay
    def draw_landmarks(self, frame, result):

        height, width = frame.shape[:2]

        for landmarks in result.hand_landmarks:

            points = []

            for landmark in landmarks:

                x = int(landmark.x * (width - 1))
                y = int(landmark.y * (height - 1))

                points.append((x, y))

            for start, end in HAND_CONNECTIONS:

                cv2.line(
                    frame,
                    points[start],
                    points[end],
                    (0, 255, 0),
                    2
                )

            for index, (x, y) in enumerate(points):

                cv2.circle(
                    frame,
                    (x, y),
                    4,
                    (0, 0, 255),
                    -1
                )

                cv2.putText(
                    frame,
                    str(index),
                    (x + 5, y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.35,
                    (255, 255, 255),
                    1
                )

        return frame

    def close(self):
        self.recognizer.close()


# =====================================
# CHUONG TRINH KIEM TRA
# =====================================

def main():

    controller = GestureController()

    cap = cv2.VideoCapture(0)

    previous_time = time.perf_counter()
    fps = 0

    last_action = "IDLE"

    try:

        if not cap.isOpened():
            print("Khong the mo webcam!")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        print("===== DEATH ISLAND =====")
        print("Gesture Recognition started!")
        print("Press Q to exit.")

        while True:

            ret, frame = cap.read()

            if not ret:
                print("Khong doc duoc webcam!")
                break

            # Lat anh nhu guong
            frame = cv2.flip(frame, 1)

            # Nhan dien cu chi
            result, gesture, confidence, action = (
                controller.detect(frame)
            )

            # Ve ban tay
            controller.draw_landmarks(frame, result)

            # Tinh FPS
            current_time = time.perf_counter()
            delta_time = current_time - previous_time

            if delta_time > 0:
                fps = 0.9 * fps + 0.1 / delta_time

            previous_time = current_time

            # In hanh dong khi thay doi
            if action != last_action:

                if action != "IDLE":

                    print(
                        f"Action: {action} | "
                        f"Confidence: {confidence:.2f}"
                    )

                last_action = action

            # Bang thong tin phia tren
            cv2.rectangle(
                frame,
                (0, 0),
                (frame.shape[1], 145),
                (20, 20, 20),
                -1
            )

            cv2.putText(
                frame,
                "DEATH ISLAND - GESTURE AI",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"FPS: {int(fps)}",
                (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Gesture: {gesture}",
                (10, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Confidence: {confidence * 100:.1f}%",
                (10, 115),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

            # Bang hanh dong phia duoi
            height, width = frame.shape[:2]

            cv2.rectangle(
                frame,
                (0, height - 75),
                (width, height),
                (20, 20, 20),
                -1
            )

            color = ACTION_COLORS.get(
                action,
                (180, 180, 180)
            )

            cv2.putText(
                frame,
                f"ACTION: {action}",
                (10, height - 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.85,
                color,
                2
            )

            cv2.putText(
                frame,
                "Press Q to exit",
                (10, height - 12),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.imshow(
                "Death Island - Gesture Recognition",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        cap.release()
        controller.close()
        cv2.destroyAllWindows()

        print("Gesture Recognition closed.")


if __name__ == "__main__":
    main()
