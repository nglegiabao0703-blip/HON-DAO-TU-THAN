
from .object_detection import ObjectDetector
from .item_collector import ItemCollector


ITEM_NAMES = {
    "HEALTH POTION": "Thuốc hồi máu",
    "ELECTRONIC CHIP": "Linh kiện điện tử",
    "MAP": "Bản đồ",
    "WOOD": "Gỗ",
    "METAL": "Kim loại"
}


class ItemScanner:

    def __init__(self):

        # Chi tai YOLO khi can quet vat pham
        self.detector = None

        self.collector = ItemCollector()
        self.on_pickup = None
        self.active = False

        self.message = "Chưa bật quét vật phẩm"


    @property
    def inventory(self):

        return self.collector.inventory


    # =================================
    # BAT CHE DO QUET VAT PHAM
    # =================================

    def start(self):

        if self.detector is None:

            self.detector = ObjectDetector()

        self.collector.visible_since.clear()
        self.collector.missing_since.clear()

        self.active = True

        self.message = "Đưa vật phẩm thật vào camera"

        print("Đã bật quét vật phẩm!")


    # =================================
    # TAT CHE DO QUET
    # =================================

    def stop(self):

        self.active = False

        self.collector.visible_since.clear()
        self.collector.missing_since.clear()

        self.message = "Đã tắt quét vật phẩm"

        print(self.message)


    # =================================
    # NHAN DIEN VA THU THAP VAT PHAM
    # =================================

    def update(self, frame):

        if not self.active:
            return frame

        detected_objects = self.detector.detect(frame)

        collected = self.collector.update(
            detected_objects
        )
        if collected and self.on_pickup is not None:
            self.on_pickup()
        self.detector.draw(
            frame,
            detected_objects
        )

        if collected:

            names = [
                ITEM_NAMES.get(item, item)
                for item in collected
            ]

            self.message = (
                "Đã thu thập: "
                + ", ".join(names)
            )

            print(self.message)

        return frame


    # =================================
    # LAY SO LUONG VAT PHAM
    # =================================

    def get_quantity(self, item):

        return self.inventory.get(item, 0)


    # =================================
    # SU DUNG THUOC HOI MAU
    # =================================

    def use_potion(self, player):

        if player.hp <= 0:
            return False

        if player.hp >= player.max_hp:

            self.message = "Máu đã đầy!"

            return False

        if self.get_quantity("HEALTH POTION") <= 0:

            self.message = "Không có thuốc hồi máu!"

            return False

        old_hp = player.hp

        player.hp = min(
            player.max_hp,
            player.hp + 30
        )

        self.inventory["HEALTH POTION"] -= 1

        healed = player.hp - old_hp
        player.heal_timer = 1.0
        player.heal_amount = healed
        self.message = f"Đã hồi {healed:.0f} máu!"

        print(self.message)

        return True

    # Su dung thuoc hoi mau cao cap
    def use_super_potion(self, player):

        if player.hp <= 0:
            return False

        if self.inventory.get("SUPER POTION", 0) <= 0:

            self.message = "Không có thuốc hồi máu cao cấp!"
            return False

        if player.hp >= player.max_hp:

            self.message = "Máu đã đầy!"
            return False

        old_hp = player.hp

        player.hp = min(
            player.max_hp,
            player.hp + 80
        )

        self.inventory["SUPER POTION"] -= 1

        healed = player.hp - old_hp

        player.heal_timer = 1.0
        player.heal_amount = healed

        self.message = f"Thuốc cao cấp: Hồi {healed:.0f} máu!"

        print(self.message)

        return True


    # Su dung pin nang luong
    def use_energy_battery(self, player):

        if player.hp <= 0:
            return False

        if self.inventory.get("ENERGY BATTERY", 0) <= 0:

            self.message = "Không có pin năng lượng!"
            return False

        if player.mp >= player.max_mp:

            self.message = "Năng lượng đã đầy!"
            return False

        old_mp = player.mp

        player.mp = min(
            player.max_mp,
            player.mp + 50
        )

        self.inventory["ENERGY BATTERY"] -= 1

        restored = player.mp - old_mp
        player.energy_timer = 1.0
        player.energy_amount = restored

        self.message = (
            f"Đã hồi {restored:.0f} năng lượng!"
        )

        print(self.message)

        return True



    # =================================
    # HIEN THI KHO DO
    # =================================

    def draw_inventory(self, screen, font, x, y):

        title = font.render(
            "KHO ĐỒ",
            True,
            (255, 215, 100)
        )

        screen.blit(title, (x, y))

        for i, (item, quantity) in enumerate(
            self.inventory.items()
        ):

            name = ITEM_NAMES.get(item, item)

            color = (
                (100, 255, 150)
                if quantity > 0
                else (180, 180, 180)
            )

            text = font.render(
                f"{name}: {quantity}",
                True,
                color
            )

            screen.blit(
                text,
                (x, y + 35 + i * 30)
            )
