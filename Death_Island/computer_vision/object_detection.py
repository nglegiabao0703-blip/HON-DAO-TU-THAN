
import cv2
import time
from pathlib import Path
from ultralytics import YOLO


# =====================================
# CAU HINH MO HINH AI
# =====================================

ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "models" / "yolo11n.pt"

MIN_CONFIDENCE = 0.40
IMAGE_SIZE = 480


# =====================================
# ANH XA VAT THE SANG VAT PHAM GAME
# =====================================

OBJECT_ITEMS = {
    "bottle": "HEALTH POTION",
    "cell phone": "ELECTRONIC CHIP",
    "book": "MAP",
    "toothbrush": "WOOD",
    "remote": "METAL"
}


ITEM_COLORS = {
    "HEALTH POTION": (0, 255, 0),
    "ELECTRONIC CHIP": (255, 200, 0),
    "MAP": (0, 215, 255),
    "WOOD": (50, 150, 200),
    "METAL": (200, 200, 200)
}


# =====================================
# CLASS OBJECT DETECTOR
# =====================================

class ObjectDetector:

    def __init__(self):

        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"Khong tim thay model: {MODEL_PATH}"
            )

        print("Loading YOLO11n model...")

        self.model = YOLO(str(MODEL_PATH))

        # Chi nhan dien cac vat pham cua game
        self.target_classes = [
            class_id
            for class_id, name in self.model.names.items()
            if name in OBJECT_ITEMS
        ]

        print("YOLO11n loaded successfully!")


    # Nhan dien vat the
    def detect(self, frame):

        results = self.model.predict(
            source=frame,
            conf=MIN_CONFIDENCE,
            imgsz=IMAGE_SIZE,
            classes=self.target_classes,
            device="cpu",
            verbose=False
        )

        detected_objects = []

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls.item())
                confidence = float(box.conf.item())

                object_name = self.model.names[class_id]

                if object_name not in OBJECT_ITEMS:
                    continue

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                item_name = OBJECT_ITEMS[object_name]

                detected_objects.append({
                    "object": object_name,
                    "item": item_name,
                    "confidence": confidence,
                    "bbox": (x1, y1, x2, y2)
                })

        return detected_objects


    # Ve Bounding Box
    def draw(self, frame, detected_objects):

        for obj in detected_objects:

            x1, y1, x2, y2 = obj["bbox"]

            color = ITEM_COLORS.get(
                obj["item"],
                (0, 255, 0)
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            label = (
                f'{obj["object"]} '
                f'{obj["confidence"] * 100:.1f}%'
            )

            cv2.putText(
                frame,
                label,
                (x1, max(25, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

            cv2.putText(
                frame,
                obj["item"],
                (x1, min(frame.shape[0] - 10, y2 + 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

        return frame


# =====================================
# CHUONG TRINH KIEM TRA WEBCAM
# =====================================

def main():

    detector = ObjectDetector()

    cap = cv2.VideoCapture(0)

    previous_time = time.perf_counter()
    fps = 0

    last_items = set()

    try:

        if not cap.isOpened():
            print("Khong the mo webcam!")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        print("==============================")
        print("DEATH ISLAND - OBJECT DETECTION")
        print("Object Detection started!")
        print("Press Q to exit.")
        print("==============================")

        while True:

            ret, frame = cap.read()

            if not ret:
                print("Khong doc duoc webcam!")
                break

            frame = cv2.flip(frame, 1)

            # Nhan dien vat pham
            detected_objects = detector.detect(frame)

            # Ve khung vat the
            detector.draw(frame, detected_objects)

            # Tinh FPS
            current_time = time.perf_counter()
            delta_time = current_time - previous_time

            if delta_time > 0:
                fps = 0.9 * fps + 0.1 / delta_time

            previous_time = current_time

            # Lay danh sach vat pham hien tai
            current_items = {
                obj["item"]
                for obj in detected_objects
            }

            # In vat pham moi phat hien
            for item in current_items - last_items:

                print(f"Detected item: {item}")

            last_items = current_items

            # Hien thi thong tin
            cv2.putText(
                frame,
                "DEATH ISLAND - OBJECT AI",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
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

            cv2.putText(
                frame,
                f"Objects: {len(detected_objects)}",
                (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

            # Bang tai nguyen phia duoi
            height, width = frame.shape[:2]

            cv2.rectangle(
                frame,
                (0, height - 70),
                (width, height),
                (20, 20, 20),
                -1
            )

            if detected_objects:

                best_object = max(
                    detected_objects,
                    key=lambda obj: obj["confidence"]
                )

                item_text = f'ITEM: {best_object["item"]}'

                item_color = ITEM_COLORS[
                    best_object["item"]
                ]

            else:

                item_text = "ITEM: NONE"
                item_color = (180, 180, 180)

            cv2.putText(
                frame,
                item_text,
                (10, height - 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                item_color,
                2
            )

            cv2.putText(
                frame,
                "Press Q to exit",
                (10, height - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.imshow(
                "Death Island - Object Detection",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        cap.release()
        cv2.destroyAllWindows()

        print("Object Detection closed.")


if __name__ == "__main__":
    main()
