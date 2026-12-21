
import pygame
from day17_balance import skill_damage


class SkillSystem:

    def __init__(self):

        # Thời gian duy trì kỹ năng
        self.shield_timer = 0
        self.slow_timer = 0

        # Hiệu ứng hình ảnh
        self.effect_timer = 0
        self.effect_duration = 0.5
        self.effect_radius = 0
        self.effect_color = (255, 255, 255)
        self.effect_position = pygame.Vector2(0, 0)

        # Thông báo kỹ năng
        self.message = ""
        self.message_timer = 0

        # Năng lượng tiêu hao
        self.costs = {
            "ENERGY SHIELD": 20,
            "SHOCKWAVE": 25,
            "TIME SLOW": 30,
            "ULTIMATE": 50
        }


    def notify(self, message):

        self.message = message
        self.message_timer = 2.0


    # =====================================
    # KÍCH HOẠT KỸ NĂNG
    # =====================================

    def activate(self, action, player, enemy):

        if player.hp <= 0:
            return False

        if action not in self.costs:
            return False

        cost = self.costs[action]

        if player.mp < cost:

            self.notify("Không đủ năng lượng!")

            return False

        player.mp -= cost

        # KỸ NĂNG 1: KHIÊN NĂNG LƯỢNG
        if action == "ENERGY SHIELD":

            self.shield_timer = 3.0

            self.notify("Đã kích hoạt khiên năng lượng!")

        # KỸ NĂNG 2: XUNG KÍCH
        elif action == "SHOCKWAVE":

            self.create_effect(
                player.position,
                160,
                (255, 210, 70)
            )

            targets = enemy if isinstance(enemy, (tuple, list)) else (enemy,)
            for target in targets:
                if target.alive and target.position.distance_to(player.position) <= 160:
                    target.take_damage(skill_damage("SHOCKWAVE", player.level))

            self.notify("Xung kích!")

        # KỸ NĂNG 3: LÀM CHẬM THỜI GIAN
        elif action == "TIME SLOW":

            self.slow_timer = 5.0

            self.notify("Làm chậm thời gian!")

        # KỸ NĂNG 4: BÃO NĂNG LƯỢNG
        elif action == "ULTIMATE":

            self.create_effect(
                player.position,
                280,
                (220, 90, 255)
            )

            targets = enemy if isinstance(enemy, (tuple, list)) else (enemy,)
            for target in targets:
                if target.alive and target.position.distance_to(player.position) <= 280:
                    target.take_damage(skill_damage("ULTIMATE", player.level))

            self.notify("BÃO NĂNG LƯỢNG!")

        print(self.message)

        return True


    # =====================================
    # TẠO HIỆU ỨNG KỸ NĂNG
    # =====================================

    def create_effect(self, position, radius, color):

        self.effect_position = position.copy()

        self.effect_radius = radius

        self.effect_color = color

        self.effect_timer = self.effect_duration


    # =====================================
    # CẬP NHẬT THỜI GIAN
    # =====================================

    def update(self, dt):

        self.shield_timer = max(
            0, self.shield_timer - dt
        )

        self.slow_timer = max(
            0, self.slow_timer - dt
        )

        self.effect_timer = max(
            0, self.effect_timer - dt
        )

        self.message_timer = max(
            0, self.message_timer - dt
        )


    # =====================================
    # HIỂN THỊ HIỆU ỨNG TRONG GAME
    # =====================================

    def draw(self, screen, player, font):

        x = int(player.position.x)
        y = int(player.position.y)
        show_legacy_vfx = False
        # Hiệu ứng khiên
        if show_legacy_vfx and self.shield_timer > 0:

            pygame.draw.circle(
                screen,
                (60, 180, 255),
                (x, y),
                36,
                4
            )

            pygame.draw.circle(
                screen,
                (150, 225, 255),
                (x, y),
                42,
                2
            )

        # Hiệu ứng làm chậm thời gian
        if show_legacy_vfx and self.slow_timer > 0:

            pygame.draw.circle(
                screen,
                (170, 100, 255),
                (x, y),
                55,
                3
            )

        # Hiệu ứng xung kích và tuyệt kỹ
        if show_legacy_vfx and self.effect_timer > 0:

            progress = (
                1 - self.effect_timer
                / self.effect_duration
            )

            radius = max(
                10,
                int(self.effect_radius * progress)
            )

            effect_x = int(self.effect_position.x)
            effect_y = int(self.effect_position.y)

            pygame.draw.circle(
                screen,
                self.effect_color,
                (effect_x, effect_y),
                radius,
                5
            )

        # Thông báo kỹ năng
        if self.message_timer > 0:

            text = font.render(
                self.message,
                True,
                (255, 225, 100)
            )

            rect = text.get_rect(
                center=(screen.get_width() // 2, 125)
            )

            screen.blit(text, rect)

        # Thời gian duy trì kỹ năng
        status = []

        if self.shield_timer > 0:

            status.append(
                f"Khiên: {self.shield_timer:.1f}s"
            )

        if self.slow_timer > 0:

            status.append(
                f"Làm chậm: {self.slow_timer:.1f}s"
            )

        if status:

            text = font.render(
                " | ".join(status),
                True,
                (235, 235, 255)
            )

            rect = text.get_rect(
                center=(screen.get_width() // 2, 155)
            )

            screen.blit(text, rect)
