import pygame
import random
import math


def create_military_base_background(width=1280, height=720):

    background = pygame.Surface((1280, 720))
    background.fill((29, 36, 31))

    rng = random.Random(411)

    # =====================================
    # SAN BE TONG QUAN SU
    # =====================================

    for x in range(0, 1280, 64):
        for y in range(110, 670, 64):

            shade = rng.randint(58, 72)

            pygame.draw.rect(
                background,
                (shade, shade + 5, shade - 3),
                (x, y, 64, 64)
            )

            pygame.draw.rect(
                background,
                (39, 46, 40),
                (x, y, 64, 64),
                2
            )

    # Vet nut tren san

    for _ in range(100):

        x = rng.randint(15, 1250)
        y = rng.randint(170, 590)

        pygame.draw.lines(
            background,
            (42, 48, 41),
            False,
            [
                (x, y),
                (x + 7, y + 4),
                (x + 13, y - 2),
                (x + 20, y + 5)
            ],
            1
        )

    # =====================================
    # TUONG CAN CU
    # =====================================

    pygame.draw.rect(
        background,
        (35, 44, 36),
        (0, 105, 1280, 65)
    )

    pygame.draw.rect(
        background,
        (100, 110, 93),
        (0, 160, 1280, 8)
    )

    for x in range(0, 1280, 160):

        pygame.draw.rect(
            background,
            (65, 75, 62),
            (x, 105, 12, 65)
        )

    # =====================================
    # DEN CANH BAO
    # =====================================

    for x in range(70, 1250, 160):

        glow = pygame.Surface(
            (100, 55),
            pygame.SRCALPHA
        )

        pygame.draw.ellipse(
            glow,
            (255, 40, 25, 45),
            (0, 0, 100, 55)
        )

        background.blit(glow, (x - 50, 105))

        pygame.draw.rect(
            background,
            (100, 30, 25),
            (x - 25, 125, 50, 18),
            border_radius=4
        )

        pygame.draw.rect(
            background,
            (255, 70, 45),
            (x - 18, 129, 36, 8),
            border_radius=3
        )

    # =====================================
    # THUNG TIEP TE
    # =====================================

    crate_positions = [
        (50, 185),
        (150, 185),
        (250, 185),
        (350, 185),
        (450, 185)
    ]

    for x, y in crate_positions:

        pygame.draw.rect(
            background,
            (25, 32, 25),
            (x + 5, y + 5, 76, 60),
            border_radius=4
        )

        pygame.draw.rect(
            background,
            (112, 111, 75),
            (x, y, 76, 60),
            border_radius=4
        )

        pygame.draw.rect(
            background,
            (49, 55, 37),
            (x, y, 76, 60),
            3,
            border_radius=4
        )

        pygame.draw.line(
            background,
            (72, 76, 50),
            (x + 8, y + 8),
            (x + 68, y + 52),
            6
        )

        pygame.draw.line(
            background,
            (72, 76, 50),
            (x + 68, y + 8),
            (x + 8, y + 52),
            6
        )

        for bx, by in [
            (x + 6, y + 6),
            (x + 70, y + 6),
            (x + 6, y + 54),
            (x + 70, y + 54)
        ]:

            pygame.draw.circle(
                background,
                (165, 165, 130),
                (bx, by),
                3
            )

    # =====================================
    # DAU TRUONG BOSS TITAN OMEGA
    # =====================================

    arena_center = (650, 380)
    arena_radius = 185

    pygame.draw.circle(
        background,
        (85, 94, 79),
        arena_center,
        arena_radius
    )

    pygame.draw.circle(
        background,
        (47, 55, 45),
        arena_center,
        arena_radius,
        8
    )

    # Vong canh bao vang

    arena_rect = pygame.Rect(
        arena_center[0] - arena_radius,
        arena_center[1] - arena_radius,
        arena_radius * 2,
        arena_radius * 2
    )

    for angle in range(0, 360, 20):

        pygame.draw.arc(
            background,
            (190, 165, 75),
            arena_rect,
            math.radians(angle),
            math.radians(angle + 12),
            4
        )

    pygame.draw.circle(
        background,
        (126, 133, 108),
        arena_center,
        130,
        3
    )

    pygame.draw.circle(
        background,
        (105, 115, 95),
        arena_center,
        65,
        2
    )

    # Dau chu thap giua dau truong

    pygame.draw.line(
        background,
        (120, 130, 109),
        (610, 380),
        (690, 380),
        3
    )

    pygame.draw.line(
        background,
        (120, 130, 109),
        (650, 340),
        (650, 420),
        3
    )

    # =====================================
    # MAY DIEU KHIEN QUAN SU
    # =====================================

    for x in (760, 970):

        y = 185

        pygame.draw.rect(
            background,
            (25, 33, 28),
            (x + 5, y + 5, 175, 65),
            border_radius=6
        )

        pygame.draw.rect(
            background,
            (75, 86, 77),
            (x, y, 175, 65),
            border_radius=6
        )

        pygame.draw.rect(
            background,
            (10, 32, 23),
            (x + 10, y + 10, 90, 40)
        )

        points = []

        for i in range(8):

            points.append(
                (
                    x + 15 + i * 11,
                    y + 30 + rng.randint(-12, 12)
                )
            )

        pygame.draw.lines(
            background,
            (75, 240, 110),
            False,
            points,
            2
        )

        for i in range(3):

            pygame.draw.circle(
                background,
                (250, 60, 40) if i == 0
                else (75, 210, 90),
                (x + 115 + i * 20, y + 20),
                5
            )

        for i in range(4):

            pygame.draw.rect(
                background,
                (145, 155, 135),
                (x + 110 + i * 14, y + 40, 9, 8)
            )

    # =====================================
    # BAO CAT PHONG THU
    # =====================================

    for x in range(35, 900, 55):

        pygame.draw.ellipse(
            background,
            (35, 40, 29),
            (x + 3, 558, 52, 28)
        )

        pygame.draw.ellipse(
            background,
            (124, 119, 78),
            (x, 553, 52, 28)
        )

        pygame.draw.ellipse(
            background,
            (151, 143, 95),
            (x + 5, 555, 42, 15)
        )

    # =====================================
    # BAI DAP TRUC THANG GIAI CUU
    # =====================================

    rescue_center = (1120, 510)

    pygame.draw.circle(
        background,
        (29, 40, 32),
        rescue_center,
        73
    )

    pygame.draw.circle(
        background,
        (73, 88, 69),
        rescue_center,
        68
    )

    pygame.draw.circle(
        background,
        (195, 210, 175),
        rescue_center,
        64,
        4
    )

    # Chu H tren bai dap

    pygame.draw.line(
        background,
        (220, 230, 205),
        (1095, 480),
        (1095, 540),
        12
    )

    pygame.draw.line(
        background,
        (220, 230, 205),
        (1145, 480),
        (1145, 540),
        12
    )

    pygame.draw.line(
        background,
        (220, 230, 205),
        (1095, 510),
        (1145, 510),
        12
    )

    # Den bao quanh bai dap

    for angle in range(0, 360, 45):

        rad = math.radians(angle)

        lx = int(1120 + math.cos(rad) * 72)
        ly = int(510 + math.sin(rad) * 72)

        pygame.draw.circle(
            background,
            (40, 70, 40),
            (lx, ly),
            9
        )

        pygame.draw.circle(
            background,
            (120, 255, 100),
            (lx, ly),
            4
        )

    # =====================================
    # VACH CANH BAO CUOI BAN DO
    # =====================================

    pygame.draw.rect(
        background,
        (25, 31, 25),
        (0, 590, 1280, 80)
    )

    for x in range(0, 1280, 40):

        pygame.draw.polygon(
            background,
            (178, 148, 60),
            [
                (x, 600),
                (x + 16, 600),
                (x + 32, 620),
                (x + 16, 620)
            ]
        )

    pygame.draw.line(
        background,
        (85, 95, 79),
        (0, 630),
        (1280, 630),
        3
    )

    # Thay doi kich thuoc neu can

    if (width, height) != (1280, 720):

        background = pygame.transform.scale(
            background,
            (width, height)
        )

    return background