
import pygame
import math
from npc_animation import NPCVisual


NPC_DATA = {
    1: {
        "name": "Trung sĩ Mason",
        "position": (250, 300),
        "color": (90, 120, 65),
        "dialogues": [
            "Alex! Cuối cùng cũng có người sống sót.",
            "Hòn đảo này đã bị nhiễm một loại virus nguy hiểm.",
            "Hãy tiêu diệt quái vật và chế tạo thiết bị GPS.",
            "Cầm lấy thuốc hồi phục. Chúc cậu may mắn!"
        ],
        "reward": ("HEALTH POTION", 2)
    },

    2: {
        "name": "Bác sĩ Elena",
        "position": (280, 320),
        "color": (80, 160, 150),
        "dialogues": [
            "Cẩn thận! Khu rừng này chứa chất độc.",
            "Những sinh vật ở đây đã bị biến đổi gen.",
            "Hãy tìm đường đến phòng thí nghiệm.",
            "Tôi sẽ cung cấp thêm thuốc cho cậu."
        ],
        "reward": ("HEALTH POTION", 3)
    },

    3: {
        "name": "Tiến sĩ Victor",
        "position": (250, 320),
        "color": (200, 200, 210),
        "dialogues": [
            "Alex, tôi từng là thành viên dự án OMEGA.",
            "Chúng tôi đã tạo ra những sinh vật đột biến.",
            "TITAN OMEGA là thí nghiệm nguy hiểm nhất.",
            "Cậu phải đến căn cứ quân sự và tiêu diệt nó!"
        ],
        "reward": ("ELECTRONIC CHIP", 1)
    },

    4: {
        "name": "Chỉ huy Reed",
        "position": (250, 350),
        "color": (120, 130, 75),
        "dialogues": [
            "Alex! Đội giải cứu đang trên đường đến.",
            "TITAN OMEGA đang bảo vệ căn cứ.",
            "Hãy né các đòn đặc biệt và sử dụng khiên.",
            "Sau khi tiêu diệt TITAN, hãy đến bãi đáp trực thăng!"
        ],
        "reward": ("HEALTH POTION", 5)
    }
}


class NPC:

    def __init__(self, level):

        data = NPC_DATA[level]

        self.name = data["name"]
        self.position = pygame.Vector2(data["position"])
        self.color = data["color"]
        self.dialogues = data["dialogues"]
        self.reward = data["reward"]

        self.radius = 20
        self.interact_radius = 100

        self.active = False
        self.reward_given = False

        self.dialogue_index = 0
        self.visible_chars = 0.0
        self.text_speed = 45

        self.animation_time = 0
        self.visual = NPCVisual(level)

        self.font = pygame.font.Font(
            r"C:\Windows\Fonts\times.ttf", 22
        )

        self.title_font = pygame.font.Font(
            r"C:\Windows\Fonts\timesbd.ttf", 28
        )

    # Kiem tra khoang cach
    def is_near(self, player):

        return (
            self.position.distance_to(player.position)
            <= self.interact_radius
        )

    # Bat dau hoi thoai
    def interact(self, player):

        if self.active:
            return False

        if player.hp <= 0:
            return False

        if not self.is_near(player):
            return False

        self.active = True
        self.dialogue_index = 0
        self.visible_chars = 0.0

        return True

    # Cap nhat hieu ung
    def update(self, dt):

        self.animation_time += dt
        self.visual.update(dt, self.active)

        if not self.active:
            return

        content = self.dialogues[self.dialogue_index]

        self.visible_chars = min(
            len(content),
            self.visible_chars + self.text_speed * dt
        )

    # Chuyen loi thoai
    def advance(self, inventory):

        if not self.active:
            return

        content = self.dialogues[self.dialogue_index]

        if self.visible_chars < len(content):

            self.visible_chars = len(content)
            return

        self.dialogue_index += 1
        self.visible_chars = 0.0

        if self.dialogue_index >= len(self.dialogues):

            self.active = False

            # Chi tang vat pham mot lan
            if not self.reward_given:

                item, amount = self.reward

                inventory[item] = (
                    inventory.get(item, 0) + amount
                )

                self.reward_given = True
                self.visual.reward()

                print(
                    f"NPC: {self.name} tang {amount} {item}"
                )

    # Dong hoi thoai
    def close(self):

        self.active = False

    # Ve nhan vat NPC
    def draw(self, screen, player):

        x = int(self.position.x)
        y = int(self.position.y)

        # Bong nhan vat
        pygame.draw.ellipse(
            screen,
            (25, 35, 25),
            (x - 20, y + 15, 40, 12)
        )

        delta = player.position - self.position
        self.visual.face(delta.x, delta.y, self.is_near(player))
        if not self.visual.draw(screen, x, y):
            # Chan
            pygame.draw.rect(
                screen, (45, 50, 45),
                (x - 12, y + 10, 10, 16)
            )

            pygame.draw.rect(
                screen, (45, 50, 45),
                (x + 2, y + 10, 10, 16)
            )

            # Than
            pygame.draw.rect(
                screen,
                self.color,
                (x - 17, y - 10, 34, 30),
                border_radius=6
            )

            # Dau
            pygame.draw.circle(
                screen,
                (225, 185, 145),
                (x, y - 20),
                11
            )

            # Mu
            pygame.draw.ellipse(
                screen,
                self.color,
                (x - 14, y - 34, 28, 16)
            )

        # Bieu tuong nhiem vu
        offset = int(
            math.sin(self.animation_time * 4) * 4
        )

        symbol = self.title_font.render(
            "!" if not self.reward_given else "OK",
            True,
            (255, 215, 80)
        )

        screen.blit(
            symbol,
            symbol.get_rect(
                center=(x, y - 80 + offset)
            )
        )

        # Ten NPC
        name = self.font.render(
            self.name, True, (255, 225, 150)
        )

        screen.blit(
            name,
            name.get_rect(center=(x, y - 53))
        )

        # Pham vi tuong tac
        if self.is_near(player) and not self.active:

            pygame.draw.circle(
                screen,
                (130, 190, 100),
                (x, y),
                self.interact_radius,
                2
            )

            hint = self.font.render(
                "[J] Trò chuyện",
                True,
                (255, 255, 255)
            )

            screen.blit(
                hint,
                hint.get_rect(center=(x, y + 48))
            )

    # Ve giao dien hoi thoai
    def draw_dialogue(self, screen):

        if not self.active:
            return

        width, height = screen.get_size()

        overlay = pygame.Surface(
            (width, height), pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))

        panel = pygame.Rect(
            40, height - 200,
            width - 80, 170
        )

        pygame.draw.rect(
            screen,
            (15, 25, 20),
            panel,
            border_radius=12
        )

        pygame.draw.rect(
            screen,
            (210, 180, 90),
            panel,
            2,
            border_radius=12
        )

        # Ten nguoi noi
        title = self.title_font.render(
            self.name.upper(),
            True,
            (255, 215, 100)
        )

        screen.blit(
            title, (panel.x + 25, panel.y + 15)
        )

        # Noi dung hoi thoai
        content = self.dialogues[self.dialogue_index]

        visible = content[:int(self.visible_chars)]

        text = self.font.render(
            visible, True, (240, 240, 230)
        )

        screen.blit(
            text, (panel.x + 25, panel.y + 65)
        )

        # Huong dan
        hint = self.font.render(
            "ENTER: Tiếp tục | ESC: Đóng",
            True,
            (150, 210, 140)
        )

        screen.blit(
            hint,
            hint.get_rect(
                bottomright=(
                    panel.right - 20,
                    panel.bottom - 15
                )
            )
        )
