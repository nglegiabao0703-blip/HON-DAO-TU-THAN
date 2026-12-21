
import time


# =====================================
# CAU HINH BO LOC CU CHI
# =====================================

HOLD_TIME = 0.3
RELEASE_TIME = 0.4

COOLDOWNS = {
    "ATTACK": 0.5,
    "ENERGY SHIELD": 10.0,
    "SHOCKWAVE": 5.0,
    "TIME SLOW": 15.0,
    "ULTIMATE": 30.0,
    "CRAFT": 1.0
}


# =====================================
# CLASS GESTURE FILTER
# =====================================

class GestureFilter:

    def __init__(self):

        self.candidate = "IDLE"
        self.stable_action = "IDLE"

        self.candidate_since = time.monotonic()

        self.last_triggered = {
            action: float("-inf")
            for action in COOLDOWNS
        }

    # Kiem tra thoi gian hoi chieu
    def get_cooldown(self, action):

        if action not in COOLDOWNS:
            return 0.0

        elapsed = (
            time.monotonic()
            - self.last_triggered[action]
        )

        return max(
            0.0,
            COOLDOWNS[action] - elapsed
        )

    # Loc cu chi
    def update(self, action):

        now = time.monotonic()

        if action not in COOLDOWNS:
            action = "IDLE"

        # Phat hien cu chi thay doi
        if action != self.candidate:

            self.candidate = action
            self.candidate_since = now

        duration = now - self.candidate_since

        required_time = (
            RELEASE_TIME
            if action == "IDLE"
            else HOLD_TIME
        )

        # Cu chi chua du on dinh
        if duration < required_time:
            return None

        # Chong kich hoat lap
        if action == self.stable_action:
            return None

        self.stable_action = action

        if action == "IDLE":
            return None

        # Kiem tra hoi chieu
        if self.get_cooldown(action) > 0:

            print(
                f"COOLDOWN: {action} | "
                f"{self.get_cooldown(action):.1f}s"
            )

            return None

        # Kich hoat hanh dong
        self.last_triggered[action] = now

        return action


# =====================================
# CHUONG TRINH KIEM TRA BO LOC
# =====================================

def main():

    import cv2

    from gesture_recognition import GestureController

    controller = GestureController()
    gesture_filter = GestureFilter()

    cap = cv2.VideoCapture(0)

    last_event = "NONE"
    last_event_time = 0

    previous_time = time.perf_counter()
    fps = 0
    trigger_count = 0

    try:

        if not cap.isOpened():

            print("Khong the mo webcam!")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        print("============================")
        print("DEATH ISLAND - GESTURE FILTER")
        print("Press Q to exit.")
        print("============================")

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            frame = cv2.flip(frame, 1)

            # Nhan dien cu chi goc
            result, gesture, confidence, action = (
                controller.detect(frame)
            )

            # Ve cac diem ban tay
            controller.draw_landmarks(frame, result)

            # Loc va kiem tra hoi chieu
            triggered_action = gesture_filter.update(
                action
            )

            if triggered_action is not None:

                trigger_count += 1

                last_event = triggered_action
                last_event_time = time.monotonic()

                print(
                    f"TRIGGERED: {triggered_action} | "
                    f"Total: {trigger_count}"
                )

            # Tinh FPS
            current_time = time.perf_counter()

            delta_time = current_time - previous_time

            if delta_time > 0:

                fps = (
                    0.9 * fps
                    + 0.1 / delta_time
                )

            previous_time = current_time

            # Lay cu chi da loc
            stable = gesture_filter.stable_action

            cooldown = gesture_filter.get_cooldown(
                stable
            )

            height, width = frame.shape[:2]

            # Bang thong tin
            cv2.rectangle(
                frame,
                (0, 0),
                (width, 145),
                (20, 20, 20),
                -1
            )

            lines = [
                "DEATH ISLAND - GESTURE FILTER",
                f"FPS: {int(fps)}",
                f"Raw action: {action}",
                f"Stable action: {stable}",
                f"Cooldown: {cooldown:.1f}s"
            ]

            for i, text in enumerate(lines):

                cv2.putText(
                    frame,
                    text,
                    (10, 25 + i * 27),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0) if i == 0
                    else (255, 255, 255),
                    2
                )

            # Bang ket qua phia duoi
            cv2.rectangle(
                frame,
                (0, height - 85),
                (width, height),
                (20, 20, 20),
                -1
            )

            if time.monotonic() - last_event_time < 2:

                event_color = (0, 255, 0)

            else:

                event_color = (180, 180, 180)

            cv2.putText(
                frame,
                f"LAST EVENT: {last_event}",
                (10, height - 55),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                event_color,
                2
            )

            cv2.putText(
                frame,
                f"Total triggers: {trigger_count}",
                (10, height - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Press Q to exit",
                (10, height - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.imshow(
                "Death Island - Gesture Filter",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):

                break

    finally:

        cap.release()
        controller.close()
        cv2.destroyAllWindows()

        print("Gesture Filter closed.")


if __name__ == "__main__":

    main()
