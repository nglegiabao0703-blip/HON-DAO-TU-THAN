import pygame
import random
POISON_POOLS = [
    (270, 510, 160, 75),
    (650, 180, 140, 65),
    (880, 490, 180, 80)
]

POISON_DAMAGE = 5
POISON_INTERVAL = 1.0

def create_forest_background(width=1280, height=720):

    background = pygame.Surface((width, height))
    rng = random.Random(2026)

    # 1. Nen dat rung
    background.fill((35, 54, 38))

    # 2. Chi tiet mat dat
    for _ in range(3500):

        x = rng.randint(0, width - 1)
        y = rng.randint(0, height - 1)

        color = rng.choice([
            (42, 65, 44),
            (48, 72, 46),
            (30, 48, 32),
            (65, 78, 48)
        ])

        pygame.draw.circle(
            background,
            color,
            (x, y),
            rng.randint(1, 3)
        )

    # 3. Duong mon trong rung
    path_points = [
        (-50, 420),
        (150, 360),
        (350, 430),
        (550, 320),
        (750, 390),
        (950, 300),
        (1330, 350)
    ]

    pygame.draw.lines(
        background,
        (48, 51, 32),
        False,
        path_points,
        150
    )

    pygame.draw.lines(
        background,
        (87, 86, 54),
        False,
        path_points,
        115
    )

    # 4. Vung nuoc nhiem doc
    poison_pools = POISON_POOLS
    for x, y, w, h in poison_pools:

        pygame.draw.ellipse(
            background,
            (21, 39, 25),
            (x - 8, y - 8, w + 16, h + 16)
        )

        pygame.draw.ellipse(
            background,
            (49, 105, 49),
            (x, y, w, h)
        )

        pygame.draw.ellipse(
            background,
            (82, 150, 54),
            (x + 12, y + 12, w - 24, h - 24),
            2
        )

        for _ in range(12):

            bx = rng.randint(x + 20, x + w - 20)
            by = rng.randint(y + 15, y + h - 15)

            pygame.draw.circle(
                background,
                (110, 185, 65),
                (bx, by),
                rng.randint(2, 5),
                1
            )

    # 5. Da phu reu
    for _ in range(65):

        x = rng.randint(30, width - 30)
        y = rng.choice([
            rng.randint(130, 200),
            rng.randint(550, 640)
        ])

        size = rng.randint(8, 20)

        pygame.draw.ellipse(
            background,
            (25, 35, 27),
            (x, y + 5, size * 2, size)
        )

        pygame.draw.ellipse(
            background,
            (80, 95, 80),
            (x, y, size * 2, size)
        )

        pygame.draw.ellipse(
            background,
            (65, 110, 48),
            (x + 3, y, size, size // 2)
        )

    # 6. Cay co thu va bui ram
    for _ in range(100):

        x = rng.randint(0, width)

        y = rng.choice([
            rng.randint(80, 150),
            rng.randint(610, 710)
        ])

        radius = rng.randint(25, 55)

        pygame.draw.circle(
            background,
            (16, 29, 20),
            (x + 7, y + 10),
            radius
        )

        pygame.draw.circle(
            background,
            (24, 51, 29),
            (x, y),
            radius
        )

        pygame.draw.circle(
            background,
            (38, 75, 37),
            (x - 8, y - 8),
            int(radius * 0.75)
        )

        pygame.draw.circle(
            background,
            (49, 87, 42),
            (x - 12, y - 12),
            int(radius * 0.4)
        )

    # 7. Nam phat sang
    for _ in range(45):

        x = rng.randint(50, width - 50)

        y = rng.choice([
            rng.randint(180, 220),
            rng.randint(535, 585)
        ])

        pygame.draw.circle(
            background,
            (45, 85, 37),
            (x, y),
            13
        )

        pygame.draw.line(
            background,
            (145, 165, 105),
            (x, y),
            (x, y + 8),
            3
        )

        pygame.draw.circle(
            background,
            (125, 230, 65),
            (x, y),
            6
        )

        pygame.draw.circle(
            background,
            (195, 255, 130),
            (x - 2, y - 2),
            2
        )

    return background

def is_in_poison(position):
    
    for x, y, w, h in POISON_POOLS:

        center_x = x + w / 2
        center_y = y + h / 2

        dx = (position.x - center_x) / (w / 2)
        dy = (position.y - center_y) / (h / 2)

        if dx * dx + dy * dy <= 1:
            return True

    return False


def update_poison(player, dt):

    if player.hp <= 0:
        return

    if not is_in_poison(player.position):

        player.poison_timer = 0.0

        return

    player.poison_timer += dt

    while player.poison_timer >= POISON_INTERVAL:

        player.poison_timer -= POISON_INTERVAL

        player.hp = max(
            0,
            player.hp - POISON_DAMAGE
        )

        print("Alex mất máu do nước độc!")

        if player.hp <= 0:
            break