
import pygame
import math
import random


# =====================================
# HE THONG HAT HIEU UNG
# =====================================

class Particle:

    def __init__(self, position, color):

        self.position = pygame.Vector2(position)

        angle = random.uniform(0, 360)
        speed = random.uniform(60, 220)

        self.velocity = pygame.Vector2(speed, 0).rotate(angle)

        self.color = color

        self.life = random.uniform(0.25, 0.65)
        self.max_life = self.life

        self.size = random.randint(2, 6)

    def update(self, dt):

        self.position += self.velocity * dt

        self.velocity *= math.exp(-3 * dt)

        self.life -= dt

    def draw(self, surface):

        if self.life <= 0:
            return

        ratio = self.life / self.max_life

        alpha = int(255 * ratio)

        radius = max(1, int(self.size * ratio))

        x = int(self.position.x)
        y = int(self.position.y)

        pygame.draw.circle(
            surface,
            (*self.color, alpha // 4),
            (x, y),
            radius + 4
        )

        pygame.draw.circle(
            surface,
            (*self.color, alpha),
            (x, y),
            radius
        )


# =====================================
# HE THONG QUAN LY VFX
# =====================================

class VFXSystem:

    def __init__(self):

        self.particles = []
        self.slashes = []

        self.max_particles = 250
        self.max_slashes = 10

        self.layer = None

    # Tao hat nang luong
    def burst(
        self,
        position,
        color,
        amount=20
    ):

        available = max(
            0,
            self.max_particles - len(self.particles)
        )

        amount = min(amount, available)

        for _ in range(amount):

            self.particles.append(
                Particle(position, color)
            )

    # =====================================
    # HIEU UNG CHEM KIEM
    # =====================================

    def sword_slash(self, position, target=None):

        position = pygame.Vector2(position)

        angle = 0

        if target is not None:

            direction = pygame.Vector2(target) - position

            if direction.length_squared() > 0:

                angle = direction.as_polar()[1]

        if len(self.slashes) >= self.max_slashes:
            self.slashes.pop(0)

        self.slashes.append({
            "position": position,
            "angle": angle,
            "life": 0.35,
            "duration": 0.35
        })

        direction = pygame.Vector2(65, 0).rotate(angle)

        self.burst(
            position + direction,
            (255, 205, 85),
            15
        )

    # =====================================
    # HIEU UNG TRUNG DON
    # =====================================

    def hit(self, position):

        self.burst(
            position,
            (255, 175, 45),
            25
        )

        self.burst(
            position,
            (255, 240, 190),
            10
        )

    # =====================================
    # CAP NHAT HIEU UNG
    # =====================================

    def update(self, dt):

        for particle in self.particles:

            particle.update(dt)

        self.particles = [
            p for p in self.particles
            if p.life > 0
        ]

        for slash in self.slashes:

            slash["life"] -= dt

        self.slashes = [
            s for s in self.slashes
            if s["life"] > 0
        ]

    # =====================================
    # VE HIEU UNG
    # =====================================

    def draw(self, screen):

        if not self.particles and not self.slashes:
            return

        if (
            self.layer is None
            or self.layer.get_size() != screen.get_size()
        ):

            self.layer = pygame.Surface(
                screen.get_size(),
                pygame.SRCALPHA
            )

        self.layer.fill((0, 0, 0, 0))

        for slash in self.slashes:

            ratio = slash["life"] / slash["duration"]

            alpha = int(255 * ratio)

            progress = 1 - ratio

            radius = 55 + progress * 35

            position = slash["position"]

            angle = slash["angle"]

            points = []

            for i in range(25):

                degree = angle - 75 + i * 150 / 24

                offset = pygame.Vector2(
                    radius, 0
                ).rotate(degree)

                point = position + offset

                points.append(
                    (int(point.x), int(point.y))
                )

            # Lop hao quang
            pygame.draw.lines(
                self.layer,
                (255, 120, 20, alpha // 5),
                False,
                points,
                24
            )

            # Vet chem chinh
            pygame.draw.lines(
                self.layer,
                (255, 195, 60, alpha),
                False,
                points,
                8
            )

            # Loi anh sang
            pygame.draw.lines(
                self.layer,
                (255, 250, 210, alpha),
                False,
                points,
                3
            )

        for particle in self.particles:

            particle.draw(self.layer)

        screen.blit(self.layer, (0, 0))

    # Xoa hieu ung khi chuyen man
    def clear(self):

        self.particles.clear()
        self.slashes.clear()

    # =====================================
    # HIEU UNG KHIEN NANG LUONG
    # =====================================

    def draw_shield(self, screen, position, remaining):

        if remaining <= 0:
            return

        # Tao lop ve rieng cho khien
        size = 128

        if not hasattr(self, "shield_layer"):

            self.shield_layer = pygame.Surface(
                (size, size),
                pygame.SRCALPHA
            )

        layer = self.shield_layer

        layer.fill((0, 0, 0, 0))

        center = pygame.Vector2(64, 64)

        phase = remaining * 3

        pulse = math.sin(phase * 3) * 3

        radius = int(44 + pulse)

        # Lop hao quang ben ngoai
        for i in range(5):

            pygame.draw.circle(
                layer,
                (30, 140, 255, 12 + i * 8),
                (64, 64),
                radius + 12 - i * 2,
                3
            )

        # Nen khien trong suot
        pygame.draw.circle(
            layer,
            (30, 130, 255, 28),
            (64, 64),
            radius
        )

        # Vien khien phat sang
        pygame.draw.circle(
            layer,
            (40, 170, 255, 180),
            (64, 64),
            radius,
            5
        )

        pygame.draw.circle(
            layer,
            (180, 240, 255, 240),
            (64, 64),
            radius,
            2
        )

        # Vong nang luong ben trong
        pygame.draw.circle(
            layer,
            (80, 200, 255, 100),
            (64, 64),
            radius - 8,
            1
        )

        # Cac o luc giac
        for i in range(6):

            angle = i * math.pi / 3

            hex_center = center + pygame.Vector2(
                math.cos(angle),
                math.sin(angle)
            ) * 23

            points = []

            for j in range(6):

                a = j * math.pi / 3

                point = hex_center + pygame.Vector2(
                    math.cos(a),
                    math.sin(a)
                ) * 12

                points.append(
                    (int(point.x), int(point.y))
                )

            pygame.draw.polygon(
                layer,
                (100, 220, 255, 80),
                points,
                1
            )

        # Hat nang luong xoay quanh Alex
        for i in range(8):

            angle = phase + i * math.tau / 8

            x = int(
                64 + math.cos(angle) * radius
            )

            y = int(
                64 + math.sin(angle) * radius
            )

            pygame.draw.circle(
                layer,
                (50, 170, 255, 80),
                (x, y),
                6
            )

            pygame.draw.circle(
                layer,
                (200, 250, 255, 255),
                (x, y),
                3
            )

        # Khien mo dan khi sap het thoi gian
        alpha = min(
            255,
            int(remaining / 0.4 * 255)
        )

        layer.set_alpha(alpha)

        # Hien thi khien quanh Alex
        screen.blit(
            layer,
            (
                int(position[0]) - 64,
                int(position[1]) - 64
            )
        )

    # =====================================
    # HIEU UNG KHI KHIEN CHAN SAT THUONG
    # =====================================

    def shield_hit(self, position):

        self.burst(
            position,
            (50, 180, 255),
            25
        )

        self.burst(
            position,
            (190, 245, 255),
            15
        )

    # =====================================
    # HIEU UNG SONG XUNG KICH
    # =====================================

    def shockwave(self, position):

        self.burst(
            position,
            (255, 175, 40),
            40
        )

        self.burst(
            position,
            (255, 240, 170),
            20
        )

    def draw_shockwave(
        self,
        screen,
        position,
        remaining,
        duration=0.6,
        max_radius=160
    ):

        if remaining <= 0 or duration <= 0:
            return

        ratio = max(
            0, min(1, remaining / duration)
        )

        progress = 1 - ratio

        alpha = int(255 * ratio)

        size = int(max_radius * 2 + 50)

        if (
            not hasattr(self, "shockwave_layer")
            or self.shockwave_layer.get_size()
            != (size, size)
        ):

            self.shockwave_layer = pygame.Surface(
                (size, size),
                pygame.SRCALPHA
            )

        layer = self.shockwave_layer

        layer.fill((0, 0, 0, 0))

        center = size // 2

        # Ban kinh song lan rong
        radius = max(
            5,
            int(15 + progress * (max_radius - 15))
        )

        # Vung nang luong
        pygame.draw.circle(
            layer,
            (255, 140, 20, alpha // 12),
            (center, center),
            radius
        )

        # Hao quang ben ngoai
        pygame.draw.circle(
            layer,
            (255, 120, 15, alpha // 5),
            (center, center),
            radius + 8,
            12
        )

        # Ba vong song xung kich
        for i in range(3):

            ring_radius = radius - i * 18

            if ring_radius <= 5:
                continue

            ring_alpha = max(
                0,
                alpha - i * 35
            )

            pygame.draw.circle(
                layer,
                (255, 180, 45, ring_alpha),
                (center, center),
                ring_radius,
                5
            )

            pygame.draw.circle(
                layer,
                (255, 245, 180, ring_alpha),
                (center, center),
                ring_radius,
                2
            )

        # Cac tia nang luong
        for i in range(24):

            angle = (
                i * math.tau / 24
                + progress * 0.3
            )

            start_radius = max(0, radius - 22)

            end_radius = radius + 12

            start = (
                int(center + math.cos(angle) * start_radius),
                int(center + math.sin(angle) * start_radius)
            )

            end = (
                int(center + math.cos(angle) * end_radius),
                int(center + math.sin(angle) * end_radius)
            )

            pygame.draw.line(
                layer,
                (255, 220, 100, alpha),
                start,
                end,
                2
            )

        # Loi nang luong o trung tam
        core_radius = max(
            3,
            int(28 * ratio)
        )

        pygame.draw.circle(
            layer,
            (255, 220, 100, alpha // 3),
            (center, center),
            core_radius + 8
        )

        pygame.draw.circle(
            layer,
            (255, 250, 210, alpha),
            (center, center),
            core_radius,
            2
        )

        # Hien thi len man hinh
        screen.blit(
            layer,
            (
                int(position[0]) - center,
                int(position[1]) - center
            )
        )

    # =====================================
    # HIEU UNG LAM CHAM THOI GIAN
    # =====================================

    def time_slow(self, position):

        self.burst(
            position,
            (155, 80, 255),
            35
        )

        self.burst(
            position,
            (220, 190, 255),
            15
        )

    def draw_time_slow(
        self,
        screen,
        position,
        remaining
    ):

        if remaining <= 0:
            return

        size = 240

        if not hasattr(self, "time_layer"):

            self.time_layer = pygame.Surface(
                (size, size),
                pygame.SRCALPHA
            )

        layer = self.time_layer

        layer.fill((0, 0, 0, 0))

        center = size // 2

        phase = -remaining * 1.8

        pulse = math.sin(remaining * 5) * 3

        radius = int(85 + pulse)

        # Nen nang luong mau tim
        pygame.draw.circle(
            layer,
            (130, 60, 230, 25),
            (center, center),
            radius
        )

        # Hao quang ben ngoai
        for i in range(5):

            pygame.draw.circle(
                layer,
                (140, 70, 255, 15 + i * 8),
                (center, center),
                radius + 12 - i * 2,
                3
            )

        # Vong dong ho chinh
        pygame.draw.circle(
            layer,
            (155, 90, 255, 200),
            (center, center),
            radius,
            5
        )

        pygame.draw.circle(
            layer,
            (225, 200, 255, 240),
            (center, center),
            radius,
            2
        )

        # Vong tron ben trong
        pygame.draw.circle(
            layer,
            (170, 110, 255, 120),
            (center, center),
            radius - 18,
            2
        )

        # Cac vach dong ho
        for i in range(60):

            angle = (
                i * math.tau / 60 + phase
            )

            if i % 5 == 0:
                length = 14
                thickness = 3
            else:
                length = 6
                thickness = 1

            start = (
                int(center + math.cos(angle)
                    * (radius - length)),
                int(center + math.sin(angle)
                    * (radius - length))
            )

            end = (
                int(center + math.cos(angle)
                    * (radius - 4)),
                int(center + math.sin(angle)
                    * (radius - 4))
            )

            pygame.draw.line(
                layer,
                (210, 180, 255, 220),
                start,
                end,
                thickness
            )

        # Kim dong ho xoay
        for i in range(2):

            angle = phase * (i + 1) - math.pi / 2

            length = 58 if i == 0 else 38

            end = (
                int(center + math.cos(angle) * length),
                int(center + math.sin(angle) * length)
            )

            pygame.draw.line(
                layer,
                (175, 110, 255, 120),
                (center, center),
                end,
                8
            )

            pygame.draw.line(
                layer,
                (240, 220, 255, 240),
                (center, center),
                end,
                3
            )

        # Hat nang luong xoay ben ngoai
        for i in range(12):

            angle = (
                -phase * 1.5
                + i * math.tau / 12
            )

            orbit = radius + 10

            x = int(
                center + math.cos(angle) * orbit
            )

            y = int(
                center + math.sin(angle) * orbit
            )

            pygame.draw.circle(
                layer,
                (155, 75, 255, 75),
                (x, y),
                7
            )

            pygame.draw.circle(
                layer,
                (225, 195, 255, 255),
                (x, y),
                3
            )

        # Tam dong ho
        pygame.draw.circle(
            layer,
            (220, 190, 255, 180),
            (center, center),
            5
        )

        # Mo dan khi sap het ky nang
        alpha = min(
            255,
            int(remaining / 0.5 * 255)
        )

        layer.set_alpha(alpha)

        # Hien thi quanh Alex
        screen.blit(
            layer,
            (
                int(position[0]) - center,
                int(position[1]) - center
            )
        )

    # =====================================
    # HIEU UNG ULTIMATE
    # =====================================

    def ultimate(self, position):

        self.burst(
            position,
            (155, 65, 255),
            60
        )

        self.burst(
            position,
            (225, 170, 255),
            25
        )

        self.burst(
            position,
            (255, 240, 255),
            15
        )

    def draw_ultimate(
        self,
        screen,
        position,
        remaining,
        duration=0.8,
        max_radius=280
    ):

        if remaining <= 0 or duration <= 0:
            return

        ratio = max(
            0, min(1, remaining / duration)
        )

        progress = 1 - ratio

        alpha = int(255 * ratio)

        size = int(max_radius * 2 + 80)

        if (
            not hasattr(self, "ultimate_layer")
            or self.ultimate_layer.get_size()
            != (size, size)
        ):

            self.ultimate_layer = pygame.Surface(
                (size, size),
                pygame.SRCALPHA
            )

        layer = self.ultimate_layer

        layer.fill((0, 0, 0, 0))

        center = size // 2

        radius = max(
            10,
            int(30 + progress * (max_radius - 30))
        )

        # =================================
        # VUNG NANG LUONG MAU TIM
        # =================================

        pygame.draw.circle(
            layer,
            (120, 35, 230, alpha // 10),
            (center, center),
            radius
        )

        # Hao quang ben ngoai
        for i in range(5):

            pygame.draw.circle(
                layer,
                (150, 60, 255, alpha // 6),
                (center, center),
                radius + 15 - i * 3,
                4
            )

        # =================================
        # BON VONG SONG NANG LUONG
        # =================================

        for i in range(4):

            ring_radius = radius - i * 24

            if ring_radius <= 5:
                continue

            ring_alpha = max(
                0, alpha - i * 25
            )

            pygame.draw.circle(
                layer,
                (160, 70, 255, ring_alpha),
                (center, center),
                ring_radius,
                10
            )

            pygame.draw.circle(
                layer,
                (230, 195, 255, ring_alpha),
                (center, center),
                ring_radius,
                3
            )

        # =================================
        # CAC TIA SET NANG LUONG
        # =================================

        for i in range(12):

            angle = (
                i * math.tau / 12
                + progress * 0.5
            )

            points = [(center, center)]

            for j in range(1, 7):

                distance = radius * j / 6

                offset = math.sin(
                    j * 2.5 + i * 1.7
                    + progress * 12
                ) * 15

                x = (
                    center
                    + math.cos(angle) * distance
                    + math.cos(angle + math.pi / 2)
                    * offset
                )

                y = (
                    center
                    + math.sin(angle) * distance
                    + math.sin(angle + math.pi / 2)
                    * offset
                )

                points.append(
                    (int(x), int(y))
                )

            # Hao quang cua tia set
            pygame.draw.lines(
                layer,
                (120, 40, 255, alpha // 4),
                False,
                points,
                12
            )

            # Tia set chinh
            pygame.draw.lines(
                layer,
                (195, 120, 255, alpha),
                False,
                points,
                5
            )

            # Loi anh sang
            pygame.draw.lines(
                layer,
                (250, 235, 255, alpha),
                False,
                points,
                2
            )

        # =================================
        # HAT NANG LUONG BEN NGOAI
        # =================================

        for i in range(24):

            angle = (
                i * math.tau / 24
                - progress * 2
            )

            orbit = radius + 8

            x = int(
                center + math.cos(angle) * orbit
            )

            y = int(
                center + math.sin(angle) * orbit
            )

            pygame.draw.circle(
                layer,
                (180, 85, 255, alpha // 3),
                (x, y),
                8
            )

            pygame.draw.circle(
                layer,
                (235, 210, 255, alpha),
                (x, y),
                3
            )

        # =================================
        # LOI NANG LUONG TRUNG TAM
        # =================================

        core_radius = max(
            5, int(45 * ratio)
        )

        for i in range(4):

            pygame.draw.circle(
                layer,
                (185, 110, 255, alpha // 4),
                (center, center),
                core_radius + 18 - i * 5
            )

        pygame.draw.circle(
            layer,
            (220, 180, 255, alpha),
            (center, center),
            core_radius,
            4
        )

        pygame.draw.circle(
            layer,
            (255, 245, 255, alpha),
            (center, center),
            max(3, core_radius // 2)
        )

        # Hien thi Ultimate
        screen.blit(
            layer,
            (
                int(position[0]) - center,
                int(position[1]) - center
            )
        )
