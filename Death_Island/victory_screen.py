import pygame
import math


def draw_victory(screen, player, level_manager):

    width, height = screen.get_size()

    screen.fill((12, 22, 16))

    gold = (245, 210, 115)
    green = (150, 235, 155)
    white = (235, 240, 235)

    title_font = pygame.font.Font(
        r"C:\Windows\Fonts\segoeuib.ttf", 68
    )

    subtitle_font = pygame.font.Font(
        r"C:\Windows\Fonts\segoeuib.ttf", 28
    )

    normal_font = pygame.font.Font(
        r"C:\Windows\Fonts\segoeui.ttf", 22
    )

    value_font = pygame.font.Font(
        r"C:\Windows\Fonts\segoeuib.ttf", 36
    )
    def center_text(text, font, color, x, y):

        surface = font.render(text, True, color)

        screen.blit(
            surface,
            surface.get_rect(center=(x, y))
        )

    # Vien ngoai giao dien
    pygame.draw.rect(
        screen,
        gold,
        (25, 25, width - 50, height - 50),
        2,
        border_radius=12
    )

    # Hieu ung hat nang luong
    ticks = pygame.time.get_ticks() / 1000

    for i in range(35):

        px = int((i * 173) % width)

        py = int(
            (i * 97 - ticks * (20 + i % 5))
            % height
        )

        radius = 2 + i % 3

        pygame.draw.circle(
            screen,
            (65, 80, 43),
            (px, py),
            radius
        )

    # Ve cup chien thang
    cx = width // 2
    cy = 105

    pulse = int(
        55 + math.sin(ticks * 3) * 8
    )

    pygame.draw.circle(
        screen,
        (110, 90, 40),
        (cx, cy),
        pulse,
        2
    )

    pygame.draw.arc(
        screen,
        gold,
        (cx - 65, cy - 34, 65, 65),
        0,
        math.pi * 2,
        5
    )

    pygame.draw.arc(
        screen,
        gold,
        (cx, cy - 34, 65, 65),
        0,
        math.pi * 2,
        5
    )

    pygame.draw.polygon(
        screen,
        gold,
        [
            (cx - 35, cy - 40),
            (cx + 35, cy - 40),
            (cx + 25, cy + 10),
            (cx, cy + 28),
            (cx - 25, cy + 10)
        ]
    )

    pygame.draw.rect(
        screen,
        gold,
        (cx - 6, cy + 20, 12, 25)
    )

    pygame.draw.rect(
        screen,
        gold,
        (cx - 30, cy + 43, 60, 9),
        border_radius=3
    )

    # Tieu de chien thang
    center_text(
        "CHIẾN THẮNG!",
        title_font,
        gold,
        cx,
        215
    )

    center_text(
        "ALEX ĐÃ THOÁT KHỎI HÒN ĐẢO",
        subtitle_font,
        green,
        cx,
        280
    )

    center_text(
        "TITAN OMEGA đã bị tiêu diệt.",
        normal_font,
        white,
        cx,
        320
    )

    # Cac chi so tong ket
    completed = len(level_manager.completed_levels)

    stats = [
        ("MÀN HOÀN THÀNH", f"{completed}/4"),
        ("BOSS ĐÃ TIÊU DIỆT", str(completed)),
        ("CẤP ĐỘ CUỐI", str(player.level)),
        ("SÁT THƯƠNG", str(player.attack_damage))
    ]

    panel_width = 250
    panel_height = 105
    gap = 30

    total_width = panel_width * 2 + gap
    start_x = (width - total_width) // 2

    for i, (label, value) in enumerate(stats):

        x = start_x + (i % 2) * (
            panel_width + gap
        )

        y = 365 + (i // 2) * 125

        pygame.draw.rect(
            screen,
            (30, 48, 34),
            (x, y, panel_width, panel_height),
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            (85, 110, 65),
            (x, y, panel_width, panel_height),
            2,
            border_radius=8
        )

        center_text(
            label,
            normal_font,
            white,
            x + panel_width // 2,
            y + 25
        )

        center_text(
            value,
            value_font,
            gold,
            x + panel_width // 2,
            y + 70
        )

    center_text(
        "NHIỆM VỤ GIẢI CỨU THÀNH CÔNG",
        normal_font,
        green,
        cx,
        630
    )

    center_text(
        "Nhấn ESC để quay về menu",
        normal_font,
        white,
        cx,
        670
    )