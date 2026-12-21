import pygame
import random


def create_laboratory_background(width=1280, height=720):

    background = pygame.Surface((1280, 720))
    background.fill((30, 39, 44))

    rng = random.Random(309)

    # =====================================
    # SAN KIM LOAI
    # =====================================

    for x in range(0, 1280, 64):
        for y in range(110, 670, 64):

            shade = rng.randint(48, 65)

            pygame.draw.rect(
                background,
                (shade, shade + 8, shade + 12),
                (x, y, 64, 64)
            )

            pygame.draw.rect(
                background,
                (27, 35, 40),
                (x, y, 64, 64),
                2
            )

            pygame.draw.circle(
                background,
                (105, 115, 120),
                (x + 5, y + 5),
                2
            )

    # Vet xuoc tren san

    for _ in range(150):

        x = rng.randint(10, 1260)
        y = rng.randint(170, 590)

        pygame.draw.line(
            background,
            (65, 75, 80),
            (x, y),
            (x + rng.randint(4, 15), y + 3),
            1
        )

    # =====================================
    # TUONG PHONG THI NGHIEM
    # =====================================

    pygame.draw.rect(
        background,
        (28, 35, 40),
        (0, 105, 1280, 65)
    )

    pygame.draw.rect(
        background,
        (90, 105, 110),
        (0, 160, 1280, 8)
    )

    for x in range(0, 1280, 160):

        pygame.draw.rect(
            background,
            (50, 60, 65),
            (x, 105, 8, 60)
        )

    # =====================================
    # DEN CANH BAO MAU DO
    # =====================================

    for x in range(70, 1250, 160):

        glow = pygame.Surface(
            (100, 50),
            pygame.SRCALPHA
        )

        pygame.draw.ellipse(
            glow,
            (255, 30, 30, 35),
            (0, 0, 100, 50)
        )

        background.blit(glow, (x - 50, 110))

        pygame.draw.rect(
            background,
            (100, 25, 25),
            (x - 25, 125, 50, 18),
            border_radius=4
        )

        pygame.draw.rect(
            background,
            (255, 65, 45),
            (x - 18, 129, 36, 8),
            border_radius=3
        )

    # =====================================
    # BE THI NGHIEM DOT BIEN
    # =====================================

    for x in (55, 180, 305, 430):

        y = 175

        pygame.draw.rect(
            background,
            (22, 30, 32),
            (x + 5, y + 5, 95, 115),
            border_radius=12
        )

        pygame.draw.rect(
            background,
            (100, 120, 125),
            (x, y, 95, 115),
            border_radius=12
        )

        pygame.draw.rect(
            background,
            (25, 65, 40),
            (x + 7, y + 8, 81, 99),
            border_radius=9
        )

        pygame.draw.rect(
            background,
            (65, 125, 45),
            (x + 12, y + 25, 71, 72),
            border_radius=8
        )

        # Sinh vat trong be

        pygame.draw.ellipse(
            background,
            (100, 155, 65),
            (x + 30, y + 30, 35, 60)
        )

        pygame.draw.circle(
            background,
            (130, 185, 80),
            (x + 47, y + 33),
            15
        )

        # Bong khi

        for _ in range(8):

            bx = x + rng.randint(18, 76)
            by = y + rng.randint(30, 95)

            pygame.draw.circle(
                background,
                (155, 240, 100),
                (bx, by),
                rng.randint(2, 4),
                1
            )

        # Phan chieu mat kinh

        pygame.draw.line(
            background,
            (150, 205, 155),
            (x + 17, y + 17),
            (x + 17, y + 90),
            3
        )

        pygame.draw.rect(
            background,
            (50, 60, 65),
            (x + 5, y + 100, 85, 15),
            border_radius=3
        )

    # =====================================
    # DUONG ONG KIM LOAI
    # =====================================

    pipe_points = [
        (570, 185),
        (570, 230),
        (1030, 230),
        (1030, 175)
    ]

    pygame.draw.lines(
        background,
        (25, 35, 40),
        False,
        pipe_points,
        22
    )

    pygame.draw.lines(
        background,
        (95, 110, 115),
        False,
        pipe_points,
        14
    )

    pygame.draw.lines(
        background,
        (145, 155, 160),
        False,
        pipe_points,
        3
    )

    # =====================================
    # BAN DIEU KHIEN VA MAY TINH
    # =====================================

    for x in (65, 325, 585, 845):

        y = 500

        pygame.draw.rect(
            background,
            (20, 28, 32),
            (x + 6, y + 6, 205, 80),
            border_radius=8
        )

        pygame.draw.rect(
            background,
            (70, 85, 90),
            (x, y, 205, 80),
            border_radius=8
        )

        pygame.draw.rect(
            background,
            (28, 36, 40),
            (x + 5, y + 5, 195, 70),
            border_radius=6
        )

        # Man hinh may tinh

        pygame.draw.rect(
            background,
            (8, 25, 25),
            (x + 15, y + 12, 100, 42)
        )

        pygame.draw.rect(
            background,
            (65, 155, 100),
            (x + 15, y + 12, 100, 42),
            2
        )

        points = []

        for i in range(9):

            points.append(
                (
                    x + 20 + i * 11,
                    y + 32 + rng.randint(-12, 12)
                )
            )

        pygame.draw.lines(
            background,
            (70, 240, 110),
            False,
            points,
            2
        )

        # Den va nut bam

        for i in range(3):

            pygame.draw.circle(
                background,
                (240, 60, 45) if i == 0
                else (65, 220, 95),
                (x + 137 + i * 22, y + 20),
                5
            )

        for row in range(2):
            for col in range(4):

                pygame.draw.rect(
                    background,
                    (105, 115, 120),
                    (
                        x + 130 + col * 15,
                        y + 38 + row * 13,
                        10, 8
                    ),
                    border_radius=2
                )

    # =====================================
    # CUA THOAT HIEM
    # =====================================

    pygame.draw.rect(
        background,
        (95, 110, 115),
        (1180, 235, 90, 140),
        border_radius=5
    )

    pygame.draw.rect(
        background,
        (30, 40, 45),
        (1187, 242, 76, 126)
    )

    pygame.draw.line(
        background,
        (110, 125, 130),
        (1225, 242),
        (1225, 368),
        3
    )

    pygame.draw.rect(
        background,
        (255, 65, 45),
        (1205, 250, 40, 8),
        border_radius=2
    )

    # Mui ten chi loi ra

    pygame.draw.polygon(
        background,
        (220, 185, 70),
        [
            (1195, 305),
            (1228, 305),
            (1228, 293),
            (1250, 315),
            (1228, 337),
            (1228, 325),
            (1195, 325)
        ]
    )

    # =====================================
    # VACH CANH BAO CUOI SAN
    # =====================================

    pygame.draw.rect(
        background,
        (22, 28, 32),
        (0, 590, 1280, 80)
    )

    for x in range(0, 1280, 40):

        pygame.draw.polygon(
            background,
            (175, 145, 55),
            [
                (x, 590),
                (x + 16, 590),
                (x + 32, 605),
                (x + 16, 605)
            ]
        )

    pygame.draw.line(
        background,
        (75, 90, 95),
        (0, 610),
        (1280, 610),
        3
    )

    # Tra ve ban do

    if (width, height) != (1280, 720):

        background = pygame.transform.scale(
            background,
            (width, height)
        )

    return background