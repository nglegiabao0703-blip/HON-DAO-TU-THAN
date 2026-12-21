import pygame
# =====================================
# HE THONG CHE TAO VAT PHAM
# HON DAO TU THAN
# =====================================

ITEM_NAMES = {
    "HEALTH POTION": "Thuốc hồi máu",
    "ELECTRONIC CHIP": "Linh kiện điện tử",
    "MAP": "Bản đồ",
    "WOOD": "Gỗ",
    "METAL": "Kim loại",
    "SUPER POTION": "Thuốc hồi máu cao cấp",
    "ENERGY BATTERY": "Pin năng lượng",
    "IRON SWORD": "Kiếm sắt",
    "GPS DEVICE": "Thiết bị định vị"
}


RECIPES = [

    {
        "item": "SUPER POTION",
        "name": "Thuốc hồi máu cao cấp",
        "description": "Hồi tối đa 80 HP",
        "materials": {
            "HEALTH POTION": 2
        }
    },

    {
        "item": "ENERGY BATTERY",
        "name": "Pin năng lượng",
        "description": "Hồi tối đa 50 MP",
        "materials": {
            "ELECTRONIC CHIP": 2
        }
    },

    {
        "item": "IRON SWORD",
        "name": "Kiếm sắt",
        "description": "+10 sát thương khi trang bị",
        "materials": {
            "WOOD": 2,
            "METAL": 2
        }
    },

    {
        "item": "GPS DEVICE",
        "name": "Thiết bị định vị",
        "description": "Vật phẩm nhiệm vụ",
        "materials": {
            "MAP": 1,
            "ELECTRONIC CHIP": 2
        }
    }

]


class CraftingSystem:

    def __init__(self):

        self.active = False

        self.selected = 0

        self.message = "Chọn vật phẩm cần chế tạo"


    # =================================
    # MO / DONG BAN CHE TAO
    # =================================

    def toggle(self):

        self.active = not self.active

        if self.active:

            self.message = "Chọn công thức chế tạo"

        return self.active


    # =================================
    # CHON CONG THUC
    # =================================

    def move_selection(self, direction):

        self.selected = (
            self.selected + direction
        ) % len(RECIPES)

        self.message = "Đã chọn công thức"


    def get_recipe(self):

        return RECIPES[self.selected]


    # =================================
    # KIEM TRA NGUYEN LIEU
    # =================================

    def can_craft(self, inventory):

        recipe = self.get_recipe()

        for item, quantity in recipe["materials"].items():

            if inventory.get(item, 0) < quantity:

                return False

        return True


    # =================================
    # CHE TAO VAT PHAM
    # =================================

    def craft(self, inventory):

        recipe = self.get_recipe()

        if not self.can_craft(inventory):

            self.message = "Không đủ nguyên liệu!"

            print(self.message)

            return False

        # Tru nguyen lieu
        for item, quantity in recipe["materials"].items():

            inventory[item] -= quantity

        # Cong vat pham moi
        result = recipe["item"]

        inventory[result] = (
            inventory.get(result, 0) + 1
        )

        self.message = (
            "Đã chế tạo: " + recipe["name"]
        )

        print(self.message)

        return True


    # =================================
    # LAY NGUYEN LIEU CON THIEU
    # =================================

    def get_missing_materials(self, inventory):

        missing = {}

        recipe = self.get_recipe()

        for item, quantity in recipe["materials"].items():

            current = inventory.get(item, 0)

            if current < quantity:

                missing[item] = quantity - current

        return missing
        
    # =================================
    # VE GIAO DIEN BAN CHE TAO
    # =================================

    def draw(self, screen, font, inventory):

        if not self.active:
            return

        panel = pygame.Surface(
            (660, 490), pygame.SRCALPHA
        )

        panel.fill((15, 25, 22, 245))

        screen.blit(panel, (310, 115))

        pygame.draw.rect(
            screen,
            (220, 190, 100),
            (310, 115, 660, 490),
            2,
            border_radius=10
        )

        title = font.render(
            "BÀN CHẾ TẠO VẬT PHẨM",
            True,
            (255, 215, 100)
        )

        screen.blit(
            title,
            title.get_rect(center=(640, 140))
        )

        # Danh sach cong thuc
        for i, recipe in enumerate(RECIPES):

            y = 165 + i * 47

            if i == self.selected:

                color = (55, 85, 60)

            else:

                color = (30, 42, 35)

            pygame.draw.rect(
                screen,
                color,
                (330, y, 620, 42),
                border_radius=6
            )

            if i == self.selected:

                pygame.draw.rect(
                    screen,
                    (255, 215, 100),
                    (330, y, 620, 42),
                    2,
                    border_radius=6
                )

            quantity = inventory.get(
                recipe["item"], 0
            )

            text = font.render(
                f'{i + 1}. {recipe["name"]} (x{quantity})',
                True,
                (235, 235, 235)
            )

            screen.blit(text, (345, y + 10))

        # Thong tin vat pham dang chon
        recipe = self.get_recipe()

        description = font.render(
            recipe["description"],
            True,
            (100, 255, 150)
        )

        screen.blit(description, (340, 365))

        title_material = font.render(
            "Nguyên liệu yêu cầu:",
            True,
            (255, 215, 100)
        )

        screen.blit(title_material, (340, 395))

        # Kiem tra so luong nguyen lieu
        for i, (item, required) in enumerate(
            recipe["materials"].items()
        ):

            current = inventory.get(item, 0)

            name = ITEM_NAMES.get(item, item)

            color = (
                (100, 255, 150)
                if current >= required
                else (255, 100, 100)
            )

            text = font.render(
                f"{name}: {current}/{required}",
                True,
                color
            )

            screen.blit(
                text,
                (350, 425 + i * 28)
            )

        # Thong bao che tao
        message = font.render(
            self.message,
            True,
            (100, 255, 150)
        )

        screen.blit(
            message,
            message.get_rect(center=(640, 505))
        )

        # Huong dan dieu khien
        hint = font.render(
            "C: Đóng | Lên/Xuống: Chọn công thức",
            True,
            (220, 220, 220)
        )

        screen.blit(
            hint,
            hint.get_rect(center=(640, 545))
        )

        hint2 = font.render(
            "Ngón cái tay phải hoặc Enter: Chế tạo",
            True,
            (255, 215, 100)
        )

        screen.blit(
            hint2,
            hint2.get_rect(center=(640, 575))
        )
