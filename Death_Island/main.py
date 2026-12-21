
import pygame
import sys
import math
import random
import death_island_final as final
from player import Player
from alex_skills import activate_with_animation
from alex_lifecycle import draw_lifecycle_overlay
from alex_combat import attack_with_animation
from enemy import Enemy
from wave_encounter import WaveEncounter
from combat_hud_day17 import CombatHUD
from day17_balance import apply_final_boost
from skills import SkillSystem
from story import StorySystem
from npc import NPC
from vfx import VFXSystem
from sfx import SFXSystem
from level_manager import LevelManager
from victory_screen import draw_victory
from levels.forest import create_forest_background, update_poison, is_in_poison
from levels.laboratory import create_laboratory_background
from levels.military_base import create_military_base_background
from computer_vision.item_scanner import ItemScanner
from crafting import CraftingSystem

pygame.init()

# =====================================
# CAU HINH GAME
# =====================================

WIDTH = 1280
HEIGHT = 720
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HÒN ĐẢO TỬ THẦN")

clock = pygame.time.Clock()

BLACK = (12, 17, 15)
WHITE = (235, 235, 235)
RED = (190, 40, 40)
GRAY = (130, 140, 135)
GOLD = (220, 185, 100)

FONT_NORMAL = "C:/Windows/Fonts/arial.ttf"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"

title_font = pygame.font.Font(FONT_BOLD, 72)
subtitle_font = pygame.font.Font(FONT_NORMAL, 26)
button_font = pygame.font.Font(FONT_BOLD, 26)
small_font = pygame.font.Font(FONT_NORMAL, 20)
hud_font = pygame.font.Font(FONT_BOLD, 20)
status_font = pygame.font.Font(FONT_NORMAL, 16)

game_state = "menu"

# Cac nut bam
start_button = pygame.Rect(470, 265, 340, 55)
continue_button = pygame.Rect(470, 331, 340, 55)
guide_button = pygame.Rect(470, 397, 340, 55)
settings_button = pygame.Rect(470, 463, 340, 55)
exit_button = pygame.Rect(470, 529, 340, 55)
back_button = pygame.Rect(490, 610, 300, 55)

# Khu vuc di chuyen cua nhan vat
PLAY_AREA = pygame.Rect(30, 170, 1220, 420)

# Tao nhan vat
player = Player(640, 360)
# Tao quai vat
enemy = Enemy(850, 480)
#he thong ky nang
skills = SkillSystem()
vfx = VFXSystem()
sfx = SFXSystem()
sfx.load_all_sounds()
audio_message = ""
audio_message_until = 0
story = StorySystem()
story_level_seen = 0
story_ending_seen = False
npcs = {level: NPC(level) for level in range(1, 5)}
item_scanner = ItemScanner()
item_scanner.on_pickup = lambda: sfx.play("ITEM PICKUP")    
crafting = CraftingSystem()
level_manager = LevelManager()
encounter = WaveEncounter(1, enemy, player, PLAY_AREA)
combat_hud = CombatHUD()
show_inventory = False
scan_mode = False
#dieu khien = camera
hand_control = None
checkpoint = final.load_checkpoint()
settings = final.load_settings()
FPS = settings['fps']
combat_hud.shake_enabled = settings['shake']
sfx.set_sfx_volume(settings['sfx'])
sfx.set_music_volume(settings['music'])
if bool(sfx.muted) != settings['muted']:
    sfx.toggle_mute()
frame_stats = final.FrameStats()
key_skills = {pygame.K_1: "ENERGY SHIELD", pygame.K_2: "SHOCKWAVE", pygame.K_3: "TIME SLOW", pygame.K_4: "ULTIMATE"}
skill_cooldowns = {"ENERGY SHIELD":10., "SHOCKWAVE":5., "TIME SLOW":15., "ULTIMATE":30.}
cast_left = dict.fromkeys(skill_cooldowns, 0.)
menu_notice = ""

# =====================================
# HAM VE CHU
# =====================================

def draw_text(text, font, color, x, y):

    surface = font.render(text, True, color)

    rect = surface.get_rect(center=(x, y))

    screen.blit(surface, rect)


# =====================================
# HAM VE NUT BAM
# =====================================

def draw_button(rect, text):

    mouse_pos = pygame.mouse.get_pos()

    if rect.collidepoint(mouse_pos):
        color = (125, 40, 40)
        border = RED

    else:
        color = (30, 38, 34)
        border = GRAY

    pygame.draw.rect(
        screen, color, rect, border_radius=8
    )

    pygame.draw.rect(
        screen, border, rect, 2, border_radius=8
    )

    draw_text(
        text,
        button_font,
        WHITE,
        rect.centerx,
        rect.centery
    )


# =====================================
# MENU CHINH
# =====================================

def build_menu_background():
    canvas = pygame.Surface((WIDTH, HEIGHT)).convert()
    for y in range(HEIGHT):
        t = y / HEIGHT
        pygame.draw.line(canvas, (int(14+12*t),int(28+11*t),int(30+9*t)), (0,y), (WIDTH,y))
    rng = random.Random(17021)
    for i in range(65):
        x = rng.randrange(WIDTH); y = rng.randrange(HEIGHT)
        pygame.draw.circle(canvas, (43,65,61), (x,y), rng.choice((1,1,2)))
    pygame.draw.polygon(canvas,(17,31,28),[(0,580),(170,430),(340,570),(540,460),(690,590),(890,430),(1280,570),(1280,720),(0,720)])
    pygame.draw.rect(canvas,(40,63,59),(32,28,1216,664),1,border_radius=14)
    return canvas

menu_background = build_menu_background()

def draw_menu():
    screen.blit(menu_background,(0,0))
    draw_text("DỰ ÁN OMEGA  /  SINH TỒN",small_font,GOLD,640,80)
    draw_text("HÒN ĐẢO TỬ THẦN",title_font,WHITE,640,143)
    draw_text("SINH TỒN • CHIẾN ĐẤU • THOÁT HIỂM",subtitle_font,GOLD,640,208)
    draw_button(start_button,"TRÒ CHƠI MỚI")
    draw_button(continue_button, f"CHƠI TIẾP – MÀN {checkpoint['stage']}" if checkpoint else "CHƯA CÓ ĐIỂM LƯU")
    draw_button(guide_button,"HƯỚNG DẪN CHƠI")
    draw_button(settings_button,"CÀI ĐẶT")
    draw_button(exit_button,"THOÁT TRÒ CHƠI")
    draw_text(menu_notice or "Tự lưu khi vào màn mới • Camera tùy chọn [H]",small_font,WHITE,640,620)
    draw_text("DEATH ISLAND  /  FINAL EDITION  /  PYGAME + COMPUTER VISION",small_font,GRAY,640,665)


def draw_settings():
    screen.blit(menu_background,(0,0))
    draw_text("CÀI ĐẶT",title_font,GOLD,640,85)
    entries = [
        ("F6 / F7", f"Hiệu ứng âm thanh: {round(sfx.sfx_volume*100)}%"),
        ("F8 / F9", f"Nhạc nền: {round(sfx.music_volume*100)}%"),
        ("M", "Âm thanh: " + ("TẮT" if sfx.muted else "BẬT")),
        ("F10", "Rung sân đấu: " + ("BẬT" if combat_hud.shake_enabled else "TẮT")),
        ("F11", f"Giới hạn FPS: {FPS} (30 / 60)"),
        ("F12", "Xuất báo cáo FPS thực đo")]
    for i,(key,value) in enumerate(entries):
        y=176+i*58
        pygame.draw.rect(screen,(26,43,40),(290,y-21,700,47),border_radius=7)
        screen.blit(small_font.render(key,True,GOLD),(310,y-10))
        screen.blit(subtitle_font.render(value,True,WHITE),(465,y-14))
    draw_text("Cài đặt được lưu tự động. Dùng H trong game để bật/tắt camera.",small_font,WHITE,640,553)
    draw_button(back_button,"QUAY LẠI")


# =====================================
# HUONG DAN CHOI
# =====================================

def draw_guide():
    
    screen.fill((15, 23, 19))

    draw_text(
        "HƯỚNG DẪN CHƠI",
        title_font, GOLD, 640, 65
    )

    # Khung huong dan ban phim
    pygame.draw.rect(
        screen,
        (25, 38, 32),
        (50, 115, 570, 475),
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        GOLD,
        (50, 115, 570, 475),
        2,
        border_radius=10
    )

    # Khung huong dan cu chi
    pygame.draw.rect(
        screen,
        (25, 38, 32),
        (660, 115, 570, 475),
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        GOLD,
        (660, 115, 570, 475),
        2,
        border_radius=10
    )

    # Tieu de hai cot
    draw_text(
        "ĐIỀU KHIỂN BÀN PHÍM",
        subtitle_font, GOLD, 335, 140
    )

    draw_text(
        "ĐIỀU KHIỂN CỬ CHỈ",
        subtitle_font, GOLD, 945, 140
    )

    # Danh sach phim dieu khien
    keyboard_controls = [
        ("WASD", "Di chuyển nhân vật"),
        ("SHIFT", "Lướt nhanh"),
        ("SPACE", "Tấn công"),
        ("H", "Bật / tắt camera"),
        ("K", "Hiệu chỉnh tay trái"),
        ("R", "Quét vật phẩm thật"),
        ("I", "Mở / đóng kho đồ"),
        ("E", "Hồi tối đa 30 HP"),
        ("Q", "Hồi tối đa 80 HP"),
        ("F", "Hồi tối đa 50 MP"),
        ("C", "Mở / đóng bàn chế tạo"),
        ("LÊN/XUỐNG", "Chọn công thức"),
        ("ENTER", "Xác nhận chế tạo"),
        ("T", "Trang bị / tháo kiếm"),
        ("G", "Bật / tắt GPS"),
        ("ESC", "Menu (chơi lại từ điểm lưu)")
    ]

    for i, (key, description) in enumerate(
        keyboard_controls
    ):

        y = 165 + i * 26

        key_text = small_font.render(
            key, True, GOLD
        )

        desc_text = small_font.render(
            description, True, WHITE
        )

        screen.blit(key_text, (70, y))
        screen.blit(desc_text, (230, y))

    # Danh sach cu chi
    gesture_controls = [
        ("Tay trái", "Di chuyển nhân vật"),
        ("Nắm tay phải", "Tấn công"),
        ("Xòe tay phải", "Khiên năng lượng"),
        ("Hai ngón tay phải", "Xung kích"),
        ("Ngón trỏ tay phải", "Làm chậm thời gian"),
        ("I Love You tay phải", "Bão năng lượng"),
        ("Ngón cái tay trái", "Hồi máu thường"),
        ("Ngón cái tay phải", "Xác nhận chế tạo")
    ]

    for i, (gesture, description) in enumerate(
        gesture_controls
    ):

        y = 165 + i * 46

        gesture_text = small_font.render(
            gesture, True, GOLD
        )

        desc_text = small_font.render(
            description, True, (150, 255, 180)
        )

        screen.blit(gesture_text, (680, y))
        screen.blit(desc_text, (950, y))

    # Luu y su dung camera
    draw_text(
        "Đặt hai bàn tay trong vùng camera.",
        small_font, WHITE, 945, 540
    )

    draw_text(
        "Mở bàn chế tạo trước khi giơ ngón cái phải.",
        small_font, GRAY, 945, 565
    )

    # Nut quay lai
    draw_text("1: Khiên | 2: Xung kích | 3: Chậm thời gian | 4: Bão năng lượng",small_font,GOLD,640,595)
    draw_button(back_button, "QUAY LẠI")


# =====================================
# TAO BAN DO BAI BIEN
# =====================================

def create_beach():

    background = pygame.Surface((WIDTH, HEIGHT))

    # Nen cat
    background.fill((151, 137, 97))

    # Tao chi tiet co dinh
    rng = random.Random(42)

    for i in range(1800):

        x = rng.randint(0, WIDTH - 1)
        y = rng.randint(0, HEIGHT - 1)

        color = rng.choice([
            (165, 151, 109),
            (136, 124, 88),
            (177, 161, 119)
        ])

        pygame.draw.circle(
            background,
            color,
            (x, y),
            rng.randint(1, 2)
        )

    # Khu rung phia tren
    pygame.draw.rect(
        background,
        (35, 62, 39),
        (0, 0, WIDTH, 145)
    )

    # Ve cay
    for x in range(0, WIDTH + 45, 55):

        y = rng.randint(95, 125)

        pygame.draw.rect(
            background,
            (85, 58, 37),
            (x - 5, y, 10, 30)
        )

        pygame.draw.circle(
            background,
            (24, 51, 29),
            (x, y),
            32
        )

        pygame.draw.circle(
            background,
            (48, 80, 40),
            (x - 7, y - 8),
            23
        )

    # Bien phia duoi
    pygame.draw.rect(
        background,
        (38, 78, 91),
        (0, 620, WIDTH, 100)
    )

    # Duong bo bien
    waves = []

    for x in range(0, WIDTH + 10, 10):

        y = 620 + int(
            7 * math.sin(x / 55)
        )

        waves.append((x, y))

    pygame.draw.lines(
        background,
        (191, 210, 195),
        False,
        waves,
        5
    )

    # Da trang tri
    for i in range(15):

        x = rng.randint(60, WIDTH - 60)
        y = rng.randint(550, 590)

        pygame.draw.ellipse(
            background,
            (85, 91, 82),
            (x, y, 35, 20)
        )

        pygame.draw.ellipse(
            background,
            (119, 124, 109),
            (x + 3, y, 24, 13)
        )

    return background


# Chi tao ban do mot lan
beach_background = create_beach().convert()
forest_background = create_forest_background(WIDTH, HEIGHT).convert()
laboratory_background = create_laboratory_background().convert()
military_base_background = create_military_base_background().convert()
# FINAL_MAP_ART_V1
from map_art import load_map as load_final_map
beach_background = load_final_map('beach', beach_background)
forest_background = load_final_map('forest', forest_background, is_in_poison, PLAY_AREA)
laboratory_background = load_final_map('laboratory', laboratory_background)
military_base_background = load_final_map('military', military_base_background)
# END FINAL_MAP_ART_V1

# =====================================
# THANH MAU VA NANG LUONG
# =====================================

def draw_bar(x, y, width, height,
             value, max_value, color):

    ratio = max(
        0,
        min(1, value / max_value)
    )

    pygame.draw.rect(
        screen,
        (50, 55, 52),
        (x, y, width, height),
        border_radius=4
    )

    pygame.draw.rect(
        screen,
        color,
        (x, y, int(width * ratio), height),
        border_radius=4
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (x, y, width, height),
        1,
        border_radius=4
    )


# =====================================
# GIAO DIEN TRONG GAME
# =====================================

def draw_hud():

    pygame.draw.rect(
        screen,
        (15, 23, 19),
        (0, 0, WIDTH, 105)
    )

    # Thanh mau
    draw_text(
        f"Máu: {int(player.hp)}/{player.max_hp}",
        hud_font, WHITE, 155, 18
    )

    draw_bar(
        20, 32, 270, 17,
        player.hp,
        player.max_hp,
        (200, 45, 45)
    )

    # Thanh nang luong
    draw_text(
        f"Năng lượng: {int(player.mp)}/{player.max_mp}",
        hud_font, WHITE, 155, 66
    )

    draw_bar(
        20, 80, 270, 15,
        player.mp,
        player.max_mp,
        (40, 145, 220)
    )

    # Ten man choi
    draw_text(
        level_manager.get_level_name(),
        subtitle_font, GOLD, 640, 28
    )

    draw_text(
        "Nhiệm vụ: " + combat_hud.mission(level_manager.get_mission(
        player, enemy, item_scanner.inventory
        )),
        small_font, WHITE, 640, 67
    )

    # Thong tin nhan vat
    draw_text(
        f"Cấp độ: {player.level}",
        hud_font, WHITE, 1140, 25
    )

    draw_text(
        f"FPS: {int(clock.get_fps())}",
        hud_font,
        (80, 220, 100),
        1140, 60
    )

    # Huong dan phia duoi
    pygame.draw.rect(
        screen,
        (15, 23, 19),
        (0, 670, WIDTH, 50)
    )

    draw_text(
        "WASD: Di chuyển  |  SHIFT: Lướt  |  1–4: Kỹ năng  |  J: NPC  |  ESC: Menu",
        small_font, WHITE, 640, 695
    )


# =====================================
# VE MAN CHOI
# =====================================

def start_pending_story():
    
    global game_state
    global story_level_seen
    global story_ending_seen

    if game_state != "playing":
        return False

    # Cot truyen ket thuc
    if 4 in level_manager.completed_levels:

        if not story_ending_seen:

            story_ending_seen = True
            sfx.play("VICTORY")
            story.start("ending")
            game_state = "story"

            return True

        return False

    # Cot truyen khi bat dau man moi
    if level_manager.current_level != story_level_seen:

        story_level_seen = level_manager.current_level

        story.start(story_level_seen)
        game_state = "story"

        return True

    return False
def draw_audio_message():
    
    if pygame.time.get_ticks() >= audio_message_until:
        return

    panel = pygame.Surface((440, 145), pygame.SRCALPHA)

    pygame.draw.rect(
        panel,
        (12, 22, 18, 235),
        (0, 0, 440, 145),
        border_radius=12
    )

    pygame.draw.rect(
        panel,
        (80, 200, 130),
        (0, 0, 440, 145),
        2,
        border_radius=12
    )

    title = small_font.render(
        "ÂM THANH: " + ("TẮT (M)" if sfx.muted else "BẬT (M)"),
        True,
        (100, 255, 160)
    )

    panel.blit(title, (20, 12))

    volumes = [
        ("SFX", sfx.sfx_volume, (80, 220, 140)),
        ("Nhạc nền", sfx.music_volume, (255, 200, 80))
    ]

    for i, (name, volume, color) in enumerate(volumes):

        y = 42 + i * 30

        text = small_font.render(
            f"{name}: {round(volume * 100)}%",
            True,
            (255, 255, 255)
        )

        panel.blit(text, (20, y))

        pygame.draw.rect(
            panel,
            (55, 65, 60),
            (190, y + 5, 220, 12),
            border_radius=6
        )

        pygame.draw.rect(
            panel,
            (110, 115, 110) if sfx.muted else color,
            (190, y + 5, int(220 * volume), 12),
            border_radius=6
        )

    message = small_font.render(
        audio_message,
        True,
        (220, 230, 220)
    )

    panel.blit(message, (20, 110))

    screen.blit(
        panel,
        (screen.get_width() // 2 - 220, 20)
    )
def draw_game():
    if start_pending_story():
    
        screen.fill((0, 0, 0))
        story.draw(screen)
        return
    # Hien thi chien thang khi hoan thanh man cuoi
    if 4 in level_manager.completed_levels:
        draw_victory(screen, player, level_manager)
        return

    current_npc = npcs.get(level_manager.current_level)
    hud_active = (player.hp > 0 and not show_inventory and not scan_mode
                  and not crafting.active and not getattr(current_npc, 'active', False))
    combat_hud.update(encounter, dt, hud_active)

    if level_manager.current_level == 4:
            screen.blit(military_base_background, (0, 0))

    elif level_manager.current_level == 3:
        screen.blit(laboratory_background, (0, 0))

    elif level_manager.current_level == 2:
        screen.blit(forest_background, (0, 0))

    else:
        screen.blit(beach_background, (0, 0))
        # Ve diem den GPS
    if player.gps_active:

        gx = int(player.gps_target.x)
        gy = int(player.gps_target.y)

        pulse = 25 + (pygame.time.get_ticks() % 1000) // 50

        pygame.draw.circle(
            screen,
            (100, 255, 100),
            (gx, gy),
            pulse,
            2
        )

        pygame.draw.circle(
            screen,
            (150, 255, 150),
            (gx, gy),
            20,
            3
        )

        pygame.draw.polygon(
            screen,
            (180, 255, 150),
            [
                (gx, gy - 12),
                (gx + 12, gy),
                (gx, gy + 12),
                (gx - 12, gy)
            ]
        )

        target_text = small_font.render(
            "MỤC TIÊU GPS",
            True,
            (100, 255, 100)
        )

        screen.blit(
            target_text,
            target_text.get_rect(
                center=(gx, gy + 45)
            )
        )
    
    encounter.draw(screen, small_font)
    # Ve NPC cua man hien tai
    current_npc = npcs.get(level_manager.current_level)

    if current_npc is not None:
        current_npc.draw(screen, player)
    player.draw(screen, small_font)
    # Hieu ung nhiem doc
    if level_manager.current_level == 2:

        if player.hp > 0 and is_in_poison(player.position):

            px = int(player.position.x)
            py = int(player.position.y)

            pulse = 28 + (pygame.time.get_ticks() % 500) // 50

            pygame.draw.circle(
                screen,
                (130, 255, 70),
                (px, py),
                pulse,
                2
            )

            pygame.draw.circle(
                screen,
                (80, 200, 40),
                (px, py),
                25,
                2
            )

            poison_text = small_font.render(
                "NHIỄM ĐỘC! -5 HP/s",
                True,
                (170, 255, 80)
            )

            screen.blit(
                poison_text,
                poison_text.get_rect(
                    center=(px, py + 55)
                )
            )    
    skills.draw(screen, player, small_font)

    # Hieu ung Energy Shield
    vfx.draw_shield(
        screen,
        player.position,
        skills.shield_timer
    )

    # Hieu ung Time Slow
    vfx.draw_time_slow(
        screen,
        player.position,
        skills.slow_timer
    )

    # Hieu ung tan cong dien rong
    if skills.effect_timer > 0:

        area_effect = getattr(
            vfx, "area_effect", None
        )

        if area_effect == "SHOCKWAVE":

            vfx.draw_shockwave(
                screen,
                skills.effect_position,
                skills.effect_timer,
                skills.effect_duration,
                skills.effect_radius
            )

        elif area_effect == "ULTIMATE":

            vfx.draw_ultimate(
                screen,
                skills.effect_position,
                skills.effect_timer,
                skills.effect_duration,
                skills.effect_radius
            )

    # Ve Particle va vet chem
    vfx.draw(screen)
    combat_hud.draw_world(screen, PLAY_AREA)

    draw_hud()
    combat_hud.draw(screen)
    # Hien thi thanh kinh nghiem EXP
    pygame.draw.rect(
        screen,
        (15, 23, 19),
        (10, 108, 290, 48),
        border_radius=6
    )

    draw_text(
        f"EXP: {player.exp}/{player.exp_to_next_level}",
        small_font,
        GOLD,
        155,
        120
    )

    draw_bar(
        20, 135, 270, 12,
        player.exp,
        player.exp_to_next_level,
        (230, 190, 65)
    )
    
     # Hien thi vu khi va sat thuong
    if player.equipped_weapon == "IRON SWORD":
        weapon_name = "Kiếm sắt"
    else:
        weapon_name = "Tay không"

    weapon_text = small_font.render(
        f"{weapon_name} | ST: {player.attack_damage}",
        True,
        (255, 215, 100)
    )

    weapon_rect = weapon_text.get_rect(
        bottomright=(WIDTH - 20, 100)
    )

    screen.blit(weapon_text, weapon_rect)
        # Hien thi trang thai GPS
    if player.gps_active:
        gps_status = "GPS: ĐANG BẬT | G: Tắt"
        gps_color = (100, 255, 100)

    elif item_scanner.inventory.get("GPS DEVICE", 0) > 0:
        gps_status = "GPS: ĐANG TẮT | G: Bật"
        gps_color = (255, 215, 100)

    else:
        gps_status = "GPS: Chưa sở hữu"
        gps_color = (180, 180, 180)

    gps_surface = small_font.render(
        gps_status,
        True,
        gps_color
    )

    screen.blit(
        gps_surface,
        gps_surface.get_rect(
            center=(WIDTH // 2, 90)
        )
    )
    # Thong bao su dung va thu thap vat pham
    item_message = small_font.render(
        item_scanner.message,
        True,
        (100, 255, 150)
    )

    screen.blit(
        item_message,
        item_message.get_rect(center=(640, 610))
    )


    
    # Hien thi kho do
    if show_inventory:

        inventory_panel = pygame.Surface(
            (440, 440), pygame.SRCALPHA
        )

        inventory_panel.fill(
            (15, 25, 30, 230)
        )

        screen.blit(
            inventory_panel, (30, 180)
        )

        pygame.draw.rect(
            screen,
            (220, 190, 100),
            (30, 180, 440, 440),
            2,
            border_radius=8
        )

        # Noi dung kho do
        inventory = item_scanner.inventory

        gold = (255, 215, 100)
        white = (230, 235, 230)
        green = (100, 255, 150)
        gray = (150, 160, 160)

        title = small_font.render(
            "KHO ĐỒ", True, gold
        )
        screen.blit(title, (50, 195))

        # Nhom nguyen lieu
        header = small_font.render(
            "NGUYÊN LIỆU CƠ BẢN", True, gold
        )
        screen.blit(header, (50, 225))

        basic_items = [
            ("HEALTH POTION", "Thuốc hồi máu [E]"),
            ("ELECTRONIC CHIP", "Linh kiện điện tử"),
            ("MAP", "Bản đồ"),
            ("WOOD", "Gỗ"),
            ("METAL", "Kim loại")
        ]

        for i, (key, name) in enumerate(basic_items):

            quantity = inventory.get(key, 0)

            color = white if quantity > 0 else gray

            text = small_font.render(
                f"{name}: {quantity}", True, color
            )

            screen.blit(text, (50, 250 + i * 26))

        # Duong phan cach
        pygame.draw.line(
            screen,
            gold,
            (50, 385),
            (450, 385),
            1
        )

        # Nhom vat pham che tao
        header = small_font.render(
            "VẬT PHẨM ĐÃ CHẾ TẠO", True, gold
        )
        screen.blit(header, (50, 395))

        crafted_items = [
            ("SUPER POTION", "Thuốc cao cấp [Q]"),
            ("ENERGY BATTERY", "Pin năng lượng [F]"),
            ("IRON SWORD", "Kiếm sắt [T]"),
            ("GPS DEVICE", "Thiết bị định vị [G]")
        ]

        for i, (key, name) in enumerate(crafted_items):

            quantity = inventory.get(key, 0)

            color = green if quantity > 0 else gray

            text = small_font.render(
                f"{name}: {quantity}", True, color
            )

            screen.blit(text, (50, 425 + i * 26))

        # Huong dan dieu khien
        hint = small_font.render(
            "I: Đóng kho | C: Chế tạo",
            True,
            gold
        )

        screen.blit(hint, (50, 580))

        # Hien thi ban che tao
    crafting.draw(
        screen,
        small_font,
        item_scanner.inventory
    )
    # Thong bao tu tran
    if player.hp <= 0:

        draw_text(
            "BẠN ĐÃ TỬ TRẬN",
            title_font,
            RED,
            640,
            350
        )

        draw_text(
            "ESC → Menu → Chơi tiếp từ đầu màn",
            subtitle_font,
            WHITE,
            640,
            420
        )

    # Victory banner and persistent boss status are drawn by CombatHUD.



    if hand_control is not None:

        try:
            hand_control.draw_preview(screen, small_font)
            camera_text = "H: Camera đang bật"
        except Exception as error:
            camera_failed(error)
            camera_text = "Camera lỗi – dùng bàn phím"

    else:

        camera_text = "H: Bật điều khiển bằng tay"

    draw_text(
        camera_text,
        small_font,
        WHITE,
        640,
        640
    )
    if not show_inventory and not scan_mode and not crafting.active:
        labels = ("1 Khiên", "2 Xung kích", "3 Chậm TG", "4 Bão NL")
        status = "   |   ".join(f"{label}: {max(0,math.ceil(cast_left[action]))}s" if cast_left[action]>0 else f"{label}: Sẵn sàng" for label,action in zip(labels,skill_cooldowns))
        draw_text(status,status_font,GOLD,640,658)


# =====================================
# VONG LAP GAME
# =====================================

def attack_current_target():
    if show_inventory or scan_mode or crafting.active or player.hp <= 0:
        return
    target = encounter.attack(player)
    if target is not None:
        vfx.sword_slash(player.position, target.position)
        vfx.hit(target.position)
        sfx.play("ATTACK")
        sfx.play("HIT")


def cast_skill(action):
    if game_state != "playing" or player.hp <= 0 or 4 in level_manager.completed_levels or show_inventory or scan_mode or crafting.active:
        return
    if cast_left.get(action, 1) > 0:
        return
    if activate_with_animation(skills, action, player, encounter.targets()):
        cast_left[action] = skill_cooldowns[action]
        sfx.play(action)
    
        if action == "ENERGY SHIELD":

            vfx.burst(
                player.position,
                (50, 180, 255),
                20
            )

        elif action == "SHOCKWAVE":

            vfx.area_effect = action

            vfx.shockwave(player.position)

        elif action == "TIME SLOW":

            vfx.time_slow(player.position)

        elif action == "ULTIMATE":

            vfx.area_effect = action

            vfx.ultimate(player.position)

def stop_camera():
    global hand_control, scan_mode
    if scan_mode:
        try: item_scanner.stop()
        except Exception as error: print("Lỗi đóng quét:",error)
    scan_mode = False
    previous, hand_control = hand_control, None
    if previous is not None:
        try: previous.close()
        except Exception as error: print("Lỗi đóng camera:",error)
    player.hand_direction = pygame.Vector2(0,0)


def camera_failed(error):
    global show_inventory
    print("Lỗi camera/YOLO:",error)
    stop_camera()
    show_inventory = False
    item_scanner.message = "Camera lỗi. Tiếp tục bằng bàn phím (H để thử lại)."


def save_stage():
    global checkpoint, menu_notice
    if final.save_checkpoint(level_manager.current_level,player,item_scanner.inventory,npcs):
        checkpoint = final.load_checkpoint()
        menu_notice = f"Đã lưu điểm bắt đầu màn {level_manager.current_level}."
    else:
        menu_notice = "Không lưu được điểm kiểm soát. Kiểm tra quyền ghi thư mục."
        print(menu_notice)


def start_run(saved=None):
    global player, enemy, skills, vfx, item_scanner, crafting, encounter, story_level_seen, story_ending_seen, npcs, show_inventory, game_state, combat_hud, cast_left
    stop_camera()
    level_manager.reset()
    stage = saved['stage'] if saved else 1
    level_manager.current_level = stage
    level_manager.completed_levels.update(range(1,stage))
    level_data = level_manager.get_level_data()
    player = Player(*level_data['player_spawn'])
    player.gps_target = pygame.Vector2(*level_data['gps_target'])
    enemy = Enemy(*level_data['enemy_spawn'],enemy_type=level_data['enemy_type'])
    enemy.name = level_data['enemy_name']
    skills, vfx = SkillSystem(), VFXSystem()
    item_scanner = ItemScanner()
    item_scanner.on_pickup = lambda: sfx.play("ITEM PICKUP")
    crafting = CraftingSystem()
    npcs = {level:NPC(level) for level in range(1,5)}
    if saved:
        final.restore_player(saved,player,item_scanner.inventory,npcs)
    else:
        for item in ("HEALTH POTION","ELECTRONIC CHIP","WOOD","METAL","MAP"):
            item_scanner.inventory[item] = 3
    encounter = WaveEncounter(stage,enemy,player,PLAY_AREA)
    shake = combat_hud.shake_enabled
    combat_hud = CombatHUD()
    combat_hud.shake_enabled = shake
    cast_left = dict.fromkeys(skill_cooldowns,0.)
    story_level_seen = 0
    story_ending_seen = False
    story.active = False
    show_inventory = False
    game_state = "playing"
    if not saved: save_stage()


def record_frame():
    mode = None
    npc = npcs.get(level_manager.current_level)
    if game_state == "playing" and player.hp > 0 and 4 not in level_manager.completed_levels and not getattr(npc,"active",False):
        if scan_mode: mode = "scan"
        elif not show_inventory and not crafting.active: mode = "camera" if hand_control is not None else "keyboard"
    frame_stats.frame(mode)


running = True
try:
    # Start once; SDL mixer loops the track independently of game input.
    sfx.play_music("background_music.mp3")
    while running:

        dt = min(clock.tick(FPS) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    FPS = 30 if FPS == 60 else 60
                    final.save_settings(sfx,combat_hud,FPS)
                    audio_message = f"Giới hạn FPS: {FPS}"
                    audio_message_until = pygame.time.get_ticks() + 2500
                    continue
                if event.key == pygame.K_F12:
                    audio_message = "Đã xuất FPS report" if frame_stats.save() else "Không lưu được FPS report"
                    audio_message_until = pygame.time.get_ticks() + 2500
                    continue
                if event.key == pygame.K_F10:
                    combat_hud.shake_enabled = not combat_hud.shake_enabled
                    final.save_settings(sfx,combat_hud,FPS)
                    audio_message = "Rung màn hình: " + ("BẬT" if combat_hud.shake_enabled else "TẮT")
                    audio_message_until = pygame.time.get_ticks() + 2500
                    continue
                audio_result = sfx.handle_key(event.key)

                if audio_result is not None:
                    final.save_settings(sfx,combat_hud,FPS)
                    audio_message = audio_result
                    audio_message_until = pygame.time.get_ticks() + 2500
                    continue
            # Tuong tac voi NPC
            current_npc = npcs.get(level_manager.current_level)

            if game_state == "playing" and current_npc is not None:

                if current_npc.active and event.type != pygame.QUIT:

                    if event.type == pygame.KEYDOWN:

                        if event.key == pygame.K_RETURN:

                            inventory_before = item_scanner.inventory.copy()

                            current_npc.advance(item_scanner.inventory)

                            sfx.play("DIALOGUE")

                            if any(
                                amount > inventory_before.get(name, 0)
                                for name, amount in item_scanner.inventory.items()
                            ):
                                sfx.play("ITEM PICKUP")


                        elif event.key == pygame.K_ESCAPE:
                            current_npc.close()

                    continue

                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_j:
                        if not scan_mode and 4 not in level_manager.completed_levels:
                            current_npc.interact(player)
                            if current_npc.active:
                                sfx.play("NPC INTERACT")
                            continue
            # Dieu khien Cinematic Story
            if game_state == "story" and event.type != pygame.QUIT:

                if event.type == pygame.KEYDOWN:

                    if event.key in (
                        pygame.K_RETURN,
                        pygame.K_SPACE
                    ):
                        story.advance()

                    elif event.key == pygame.K_ESCAPE:

                        story.active = False
                        game_state = "menu"

                continue
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if game_state == "confirm_new":
                    if event.key == pygame.K_RETURN:
                        start_run()
                    elif event.key == pygame.K_ESCAPE:
                        game_state = "menu"
                    continue
                # Mo kho do va su dung vat pham
                if game_state == "playing":

                    if event.key in key_skills:
                        cast_skill(key_skills[event.key])
                        continue

                    if event.key == pygame.K_i:

                        show_inventory = not show_inventory

                    elif event.key == pygame.K_e:

                        item_scanner.use_potion(player)

                        print(item_scanner.message)
                    
                    elif event.key == pygame.K_q:
    
                        item_scanner.use_super_potion(player)
                    elif event.key == pygame.K_f:
    
                        item_scanner.use_energy_battery(player)
                    elif event.key == pygame.K_t:
    
                        item_scanner.message = player.toggle_weapon(
                            item_scanner.inventory
                        )

                        print(item_scanner.message)
                    elif event.key == pygame.K_g:
    
                        item_scanner.message = player.toggle_gps(
                            item_scanner.inventory
                        )

                        print(item_scanner.message)
                    # Mo va dong ban che tao
                    if event.key == pygame.K_c:

                        if player.hp > 0 and not scan_mode:

                            crafting.toggle()

                            if crafting.active:
                                show_inventory = False

                    # Dieu khien ban che tao
                    if crafting.active and player.hp > 0:

                        if event.key == pygame.K_UP:

                            crafting.move_selection(-1)

                        elif event.key == pygame.K_DOWN:

                            crafting.move_selection(1)

                        elif event.key == pygame.K_RETURN:

                            if crafting.craft(item_scanner.inventory):
                                sfx.play("CRAFT SUCCESS")


                if event.key == pygame.K_ESCAPE:

                    if game_state == "menu":
                        running = False

                    else:
                        game_state = "menu"

            
                if game_state == "playing" and 4 not in level_manager.completed_levels:

                    if event.key in (
                        pygame.K_LSHIFT,
                        pygame.K_RSHIFT
                    ):

                        player.start_dash()
                    #tấn công quái vật
                    if event.key == pygame.K_SPACE:
                        attack_current_target()
                    

                
                
                    # Hieu chinh vi tri tay trai
                    if event.key == pygame.K_k:

                        if hand_control is not None:

                            try: hand_control.calibrate()
                            except Exception as error: camera_failed(error)
                        
                    # Chuyen che do quet vat pham bang phim R
                    if event.key == pygame.K_r:

                        if hand_control is None:

                            print("Hãy nhấn H để bật camera trước!")

                        elif not scan_mode:

                            try:

                                item_scanner.start()
                                scan_mode = True
                                show_inventory = True

                                print("Chế độ quét vật phẩm")

                            except Exception as error:

                                print("Lỗi YOLO:", error)

                        else:

                            try: item_scanner.stop()
                            except Exception as error: camera_failed(error)
                            scan_mode = False
                            show_inventory = False
                            print("Chế độ chiến đấu")


                    # Bật hoặc tắt camera bằng phím H

                    if event.key == pygame.K_h:
                        if scan_mode:
                            try: item_scanner.stop()
                            except Exception as error: camera_failed(error)
                            scan_mode = False
                            show_inventory = False

                        if hand_control is None:

                            try:
                                from computer_vision.dual_hand_control import DualHandControl as HandMovement
                                hand_control = HandMovement()

                            except Exception as error:
                                camera_failed(error)

                        else:

                            stop_camera()


            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if game_state == "menu":

                        if start_button.collidepoint(event.pos):
                            # Ask once before overwriting an existing checkpoint.
                            if checkpoint is not None:
                                game_state = "confirm_new"
                            else:
                                start_run()

                        elif continue_button.collidepoint(event.pos):
                            if checkpoint is not None:
                                start_run(checkpoint)
                            else:
                                menu_notice = "Chưa có điểm lưu. Hãy bắt đầu trò chơi mới."

                        elif settings_button.collidepoint(event.pos):
                            game_state = "settings"

                        elif guide_button.collidepoint(event.pos):

                            game_state = "guide"

                        elif exit_button.collidepoint(event.pos):

                            running = False

                    elif game_state in ("guide", "settings"):

                        if back_button.collidepoint(event.pos):

                            game_state = "menu"

        start_pending_story()
    
        if game_state == "menu":

            draw_menu()

        elif game_state == "guide":
            draw_guide()

        elif game_state == "settings":
            draw_settings()

        elif game_state == "confirm_new":
            screen.blit(menu_background,(0,0))
            draw_text("BẮT ĐẦU LẠI?",title_font,GOLD,640,230)
            draw_text("Điểm lưu hiện tại sẽ bị thay thế.",subtitle_font,WHITE,640,350)
            draw_text("ENTER: Xác nhận | ESC: Hủy",subtitle_font,WHITE,640,410)

        elif game_state == "story":

            story.update(dt)

            screen.fill((0, 0, 0))
            story.draw(screen)

            if not story.active:

                game_state = "playing"

        elif game_state == "playing":
            # Cap nhat hoi thoai NPC
            current_npc = npcs.get(level_manager.current_level)

            if current_npc is not None:

                current_npc.update(dt)

                if current_npc.active:

                    draw_game()

                    current_npc.draw_dialogue(screen)
                    draw_audio_message()
                    draw_lifecycle_overlay(screen, player, game_state, level_manager)
                    pygame.display.flip()
                    frame_stats.frame(None)

                    continue
            # Tu dong tat camera khi chien thang
            if 4 in level_manager.completed_levels:

                if scan_mode or hand_control is not None:
                    stop_camera()
                player.hand_direction = pygame.Vector2(0,0)

            if hand_control is not None and 4 not in level_manager.completed_levels:
                try:
                    if scan_mode:
                        hand_control.update(item_scanner)
                        player.hand_direction = pygame.Vector2(0,0)
                    else:
                        player.hand_direction = hand_control.update()
                except Exception as error:
                    camera_failed(error)
            else:
                player.hand_direction = pygame.Vector2(0,0)

            if player.hp > 0 and 4 not in level_manager.completed_levels:

                for action_name in cast_left:
                    cast_left[action_name] = max(0.,cast_left[action_name]-dt)
                skills.update(dt)
                vfx.update(dt)

                player.update(dt, PLAY_AREA)

                # Chien dau bang tay phai
                if hand_control is not None and not scan_mode:
                    # Hoi mau bang tay trai
                    if hand_control.heal_requested:

                        item_scanner.use_potion(player)
                        print(item_scanner.message)

                        hand_control.heal_requested = False
                    # Che tao bang ngon cai tay phai
                    if crafting.active and hand_control.craft_requested:

                        if crafting.craft(item_scanner.inventory):
                            sfx.play("CRAFT SUCCESS")

                        hand_control.craft_requested = False
                    action = hand_control.triggered_action

                    if not crafting.active and hand_control.action == "ATTACK":
                        attack_current_target()
                    elif not crafting.active and not show_inventory and action in (
                        "ENERGY SHIELD",
                        "SHOCKWAVE",
                        "TIME SLOW",
                        "ULTIMATE"
                    ):

                        cast_skill(action)

                #ap dung ky nang len quai vat
                # Thuong kinh nghiem khi tieu diet quai vat
                level_before = player.level
                exp_reward, boss_killed = encounter.collect_rewards(player)
                if player.level > level_before:
                    sfx.play("LEVEL UP")
                if boss_killed:
                    sfx.play("BOSS DEFEAT")
                if exp_reward:
                    item_scanner.message = f"Nhận được {exp_reward} EXP!"
                # Tam dung quai vat khi mo kho hoac quet do
                if not show_inventory and not scan_mode and not crafting.active:
                    if level_manager.current_level == 2:
                        update_poison(player, dt)
                    player_hp_before = player.hp
                    shield_blocked = encounter.update_enemies(
                        dt,
                        player,
                        speed_multiplier=(
                            0.4 if skills.slow_timer > 0
                            else 1.0
                        ),
                        shield_active=(
                            skills.shield_timer > 0
                        )
                    )
                    if player.hp < player_hp_before:
                        sfx.play("PLAYER HURT")

                    if shield_blocked:
                        vfx.shield_hit(player.position)
                        sfx.play("SHIELD HIT")
                    if encounter.advance(dt, player):
                        item_scanner.message = f"CẢNH BÁO: {enemy.name} đã xuất hiện!"

            # Kiem tra dieu kien chuyen man
            if not show_inventory and not scan_mode and not crafting.active:

                if encounter.core.boss_defeated and combat_hud.victory_ready(encounter) and encounter.victory_animation_done() and level_manager.next_level(
                    player,
                    enemy,
                    item_scanner.inventory
                ):
                    vfx.clear()
                    vfx.area_effect = None
                    level_data = level_manager.get_level_data()

                    # Di chuyen nhan vat sang man moi
                    player.position = pygame.Vector2(
                        *level_data["player_spawn"]
                    )

                    player.dash_timer = 0

                    # Cap nhat muc tieu GPS
                    player.gps_target = pygame.Vector2(
                        *level_data["gps_target"]
                    )

                    player.gps_active = False
                    # Nang cap Alex truoc tran chien cuoi
                    if level_manager.current_level == 4:

                        if apply_final_boost(player):
                            print("ALEX ĐÃ ĐƯỢC CƯỜNG HÓA!")
                            print("+40 máu tối đa")
                            print("+20 năng lượng tối đa")
                            print("+5 sát thương")
                    # Tao quai vat man moi
                    # Tao quai vat man moi
                    enemy = Enemy(
                        *level_data["enemy_spawn"],
                        enemy_type=level_data["enemy_type"]
                    )

                    enemy.name = level_data["enemy_name"]
                    encounter = WaveEncounter(level_manager.current_level, enemy, player, PLAY_AREA)
                    cast_left = dict.fromkeys(skill_cooldowns,0.)
                    save_stage()

                    item_scanner.message = (
                        f"Hoàn thành màn {level_manager.current_level - 1}! Đã mở khóa màn {level_manager.current_level}."
                    )

            draw_game()



        if game_state not in ("playing", "story") and (hand_control is not None or scan_mode):
            stop_camera()
        draw_audio_message()
        draw_lifecycle_overlay(screen, player, game_state, level_manager)
        pygame.display.flip()
        record_frame()



finally:
    stop_camera()
    frame_stats.save()
    pygame.quit()
sys.exit()
