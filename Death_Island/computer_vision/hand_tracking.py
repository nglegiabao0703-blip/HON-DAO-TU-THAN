
import cv2
import mediapipe as mp
import time
from pathlib import Path


# =====================================
# DUONG DAN MO HINH AI
# =====================================

ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "models" / "hand_landmarker.task"


# =====================================
# CAC DUONG NOI KHOP BAN TAY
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
# CLASS HAND TRACKER
# =====================================

class HandTracker:

    def __init__(self, max_hands=2):

        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"Khong tim thay model: {MODEL_PATH}"
            )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(MODEL_PATH)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.detector = (
            mp.tasks.vision.HandLandmarker
            .create_from_options(options)
        )

        self.last_timestamp = -1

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

        result = self.detector.detect_for_video(
            mp_image, timestamp
        )

        return result

    def draw(self, frame, result):

        height, width = frame.shape[:2]

        for hand_index, landmarks in enumerate(
            result.hand_landmarks
        ):

            points = []

            # Chuyen toa do sang pixel
            for landmark in landmarks:

                x = int(landmark.x * (width - 1))
                y = int(landmark.y * (height - 1))

                x = width - 1 - x

                points.append((x, y))

            # Ve duong noi cac khop
            for start, end in HAND_CONNECTIONS:

                cv2.line(
                    frame,
                    points[start],
                    points[end],
                    (0, 255, 0),
                    2
                )

            # Ve 21 diem dac trung
            for index, (x, y) in enumerate(points):

                cv2.circle(
                    frame,
                    (x, y),
                    5,
                    (0, 0, 255),
                    -1
                )

                cv2.putText(
                    frame,
                    str(index),
                    (x + 7, y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    (255, 255, 255),
                    1
                )

            # Nhan dien tay trai va tay phai
            if result.handedness[hand_index]:

                hand_info = result.handedness[hand_index][0]

                label = hand_info.category_name
                confidence = hand_info.score

                text = f"{label} Hand {confidence * 100:.1f}%"

                x, y = points[0]

                cv2.putText(
                    frame,
                    text,
                    (max(0, x - 60), max(25, y + 30)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 255),
                    2
                )

        return frame

    def close(self):
        self.detector.close()


# =====================================
# CHUONG TRINH KIEM TRA WEBCAM
# =====================================

def main():

    tracker = HandTracker(max_hands=2)

    cap = cv2.VideoCapture(0)

    try:

        if not cap.isOpened():
            print("Khong the mo webcam!")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        previous_time = time.perf_counter()
        fps = 0

        print("Hand Tracking started!")
        print("Press Q to exit.")

        while True:

            ret, frame = cap.read()

            if not ret:
                print("Khong doc duoc webcam!")
                break

            # Nhan dien ban tay
            result = tracker.detect(frame)

            # Lat anh nhu guong
            frame = cv2.flip(frame, 1)

            # Ve ket qua
            frame = tracker.draw(frame, result)

            # Tinh FPS
            current_time = time.perf_counter()
            delta_time = current_time - previous_time

            if delta_time > 0:
                current_fps = 1 / delta_time
                fps = 0.9 * fps + 0.1 * current_fps

            previous_time = current_time

            hand_count = len(result.hand_landmarks)

            cv2.putText(
                frame,
                "DEATH ISLAND - HAND TRACKING",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"FPS: {int(fps)}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Hands: {hand_count}",
                (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Press Q to exit",
                (10, frame.shape[0] - 15),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "Death Island - Hand Tracking",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        cap.release()
        tracker.close()
        cv2.destroyAllWindows()

        print("Hand Tracking closed.")


if __name__ == "__main__":
    main()
