
import time
import cv2


if __package__:
    from .object_detection import ObjectDetector, OBJECT_ITEMS
else:
    from object_detection import ObjectDetector, OBJECT_ITEMS



# =====================================
# CAU HINH THU THAP VAT PHAM
# =====================================

HOLD_TIME = 0.8
RELEASE_TIME = 1.2
MIN_CONFIDENCE = 0.45


# =====================================
# CLASS ITEM COLLECTOR
# =====================================

class ItemCollector:

    def __init__(self):

        # Kho do
        self.inventory = {
            item: 0
            for item in OBJECT_ITEMS.values()
        }

        self.visible_since = {}
        self.missing_since = {}

        self.locked_items = set()

        self.total_collected = 0

    # Xu ly vat pham duoc nhan dien
    def update(self, detected_objects):

        now = time.monotonic()

        current_items = {
            obj["item"]
            for obj in detected_objects
            if obj["confidence"] >= MIN_CONFIDENCE
        }

        collected = []

        for item in self.inventory:

            if item not in current_items:

                self.visible_since.pop(item, None)

                # Vat pham da duoc thu thap
                if item in self.locked_items:

                    self.missing_since.setdefault(
                        item, now
                    )

                    duration = (
                        now - self.missing_since[item]
                    )

                    # Mo khoa khi vat pham bien mat
                    if duration >= RELEASE_TIME:

                        self.locked_items.discard(item)
                        self.missing_since.pop(
                            item, None
                        )

                continue

            self.missing_since.pop(item, None)

            # Chong thu thap lap
            if item in self.locked_items:
                continue

            # Bat dau tinh thoi gian nhan dien
            self.visible_since.setdefault(item, now)

            duration = (
                now - self.visible_since[item]
            )

            if duration >= HOLD_TIME:

                self.inventory[item] += 1

                self.total_collected += 1

                self.locked_items.add(item)

                collected.append(item)

                print(
                    f"COLLECTED: {item} | "
                    f"Quantity: {self.inventory[item]}"
                )

        return collected

    # Lay so luong vat pham
    def get_quantity(self, item):

        return self.inventory.get(item, 0)


# =====================================
# CHUONG TRINH KIEM TRA KHO DO
# =====================================

def main():

    detector = ObjectDetector()

    collector = ItemCollector()

    cap = cv2.VideoCapture(0)

    previous_time = time.perf_counter()
    fps = 0

    last_item = "NONE"
    last_collect_time = 0

    try:

        if not cap.isOpened():

            print("Khong the mo webcam!")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        print("============================")
        print("DEATH ISLAND - ITEM COLLECTOR")
        print("Press Q to exit.")
        print("============================")

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            frame = cv2.flip(frame, 1)

            # Nhan dien vat the
            detected_objects = detector.detect(frame)

            # Thu thap vat pham
            collected = collector.update(
                detected_objects
            )

            if collected:

                last_item = ", ".join(collected)
                last_collect_time = time.monotonic()

            # Ve Bounding Box
            detector.draw(frame, detected_objects)

            # Tinh FPS
            current_time = time.perf_counter()

            delta_time = current_time - previous_time

            if delta_time > 0:

                fps = (
                    0.9 * fps
                    + 0.1 / delta_time
                )

            previous_time = current_time

            height, width = frame.shape[:2]

            # Tao bang kho do ben phai webcam
            frame = cv2.copyMakeBorder(
                frame,
                0, 0, 0, 340,
                cv2.BORDER_CONSTANT,
                value=(20, 20, 20)
            )

            cv2.putText(
                frame,
                "DEATH ISLAND - ITEM AI",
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
                0.65,
                (0, 255, 255),
                2
            )

            # Tieu de kho do
            cv2.putText(
                frame,
                "INVENTORY",
                (width + 20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 215, 255),
                2
            )

            # Hien thi cac vat pham trong kho
            for i, (item, quantity) in enumerate(
                collector.inventory.items()
            ):

                y = 90 + i * 48

                color = (
                    (0, 255, 0)
                    if quantity > 0
                    else (180, 180, 180)
                )

                cv2.putText(
                    frame,
                    f"{item}: {quantity}",
                    (width + 20, y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    color,
                    2
                )

            # Tong so vat pham
            cv2.putText(
                frame,
                f"TOTAL: {collector.total_collected}",
                (width + 20, 350),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 255),
                2
            )

            # Thong bao thu thap thanh cong
            if time.monotonic() - last_collect_time < 2:

                cv2.rectangle(
                    frame,
                    (0, height - 45),
                    (width, height),
                    (20, 20, 20),
                    -1
                )

                cv2.putText(
                    frame,
                    f"COLLECTED: {last_item}",
                    (10, height - 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 0),
                    2
                )

            cv2.putText(
                frame,
                "Press Q to exit",
                (width + 20, height - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                1
            )

            cv2.imshow(
                "Death Island - Item Collector",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):

                break

    finally:

        cap.release()
        cv2.destroyAllWindows()

        print("===== FINAL INVENTORY =====")

        for item, quantity in collector.inventory.items():

            print(f"{item}: {quantity}")

        print("Item Collector closed.")


if __name__ == "__main__":

    main()
