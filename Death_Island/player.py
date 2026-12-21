
import pygame
from animation import AlexAnimator
from alex_movement import AlexMovement, load_movement_clips
from alex_lifecycle import AlexCombat, load_combat_clips


class Player:

    def __init__(self, x, y):

        # Thong tin nhan vat
        self.name = "Alex"
        self.level = 1
        self.exp = 0
        self.exp_to_next_level = 100
        self.level_up_timer = 0.0
        self.attack_damage = 15
        self.base_attack_damage = 15
        self.equipped_weapon = None
        self.gps_active = False
        self.gps_target = pygame.Vector2(900, 250)
        self.slash_timer = 0.0
        self.slash_duration = 0.25
        self.slash_direction = pygame.Vector2(0, 1)
        self.damage_amount = 0
        self.damage_position = pygame.Vector2(0, 0)

        # Mau va nang luong
        self.max_hp = 100
        self.hp = 100
        self.heal_timer = 0.0
        self.poison_timer = 0.0
        self.heal_amount = 0
        self.energy_timer = 0.0
        self.energy_amount = 0
        self.max_mp = 100
        self.mp = 100

        # Toc do di chuyen
        self.speed = 220
        self.dash_speed = 440

        self.radius = 20

        # Vi tri va huong di chuyen
        self.position = pygame.Vector2(x, y)
        self.facing = pygame.Vector2(0, 1)

        self.hand_direction = pygame.Vector2(0, 0)

        # He thong luot nhanh
        self.dash_cost = 15
        self.dash_duration = 0.25
        self.dash_timer = 0
        self.dash_cooldown = 0

        self.dash_direction = pygame.Vector2(0, 1)

        # Day 16: idle sprite (visual only)
        self.alex_animator = None
        self.alex_motion = AlexMovement()
        self.alex_combat = AlexCombat()
        self.alex_combat.observe_player(self)
        try:
            animator = AlexAnimator(draw_size=(96, 96))
            animator.load_sheet("idle", "idle.png", 6, 8)
            self.alex_animator = animator
            try:
                load_movement_clips(animator)
            except (OSError, ValueError, pygame.error) as error:
                print("ALEX MOVEMENT FALLBACK:", error)
            try:
                load_combat_clips(animator)
            except (OSError, ValueError, pygame.error) as error:
                print("ALEX COMBAT FALLBACK:", error)
        except (OSError, ValueError, pygame.error) as error:
            print("ALEX SPRITE FALLBACK:", error)


    # Lay huong di chuyen
   
    def get_direction(self):

        keys = pygame.key.get_pressed()

        direction = pygame.Vector2(0, 0)

        if keys[pygame.K_w]:
            direction.y -= 1

        if keys[pygame.K_s]:
            direction.y += 1

        if keys[pygame.K_a]:
            direction.x -= 1

        if keys[pygame.K_d]:
            direction.x += 1

        # Ưu tiên bàn phím
        if direction.length_squared() > 0:
            return direction.normalize()

        # Nếu không nhấn phím, sử dụng camera
        if self.hand_direction.length_squared() > 0:
            return self.hand_direction.normalize()

        return pygame.Vector2(0, 0)


    # Kich hoat luot nhanh
    def start_dash(self):

        if self.dash_timer > 0:
            return

        if self.dash_cooldown > 0:
            return

        if self.mp < self.dash_cost:
            return

        direction = self.get_direction()

        if direction.length_squared() == 0:
            direction = self.facing.copy()

        self.dash_direction = direction

        self.mp -= self.dash_cost

        self.dash_timer = self.dash_duration

        self.dash_cooldown = 0.6
    # Bat va tat thiet bi GPS
    def toggle_gps(self, inventory):

        if self.hp <= 0:
            return "Nhân vật đã tử trận!"

        if inventory.get("GPS DEVICE", 0) <= 0:

            self.gps_active = False

            return "Bạn chưa có thiết bị định vị!"

        self.gps_active = not self.gps_active

        if self.gps_active:

            return "Đã bật GPS! Hãy đi theo mũi tên."

        return "Đã tắt thiết bị định vị!"
    # Cong kinh nghiem va len cap
    def gain_exp(self, amount):

        self.exp += amount

        print(f"Alex nhận được {amount} EXP!")

        while self.exp >= self.exp_to_next_level:

            self.exp -= self.exp_to_next_level

            self.level += 1

            self.exp_to_next_level += 50

            self.max_hp += 20
            self.max_mp += 10

            self.base_attack_damage += 5

            if self.equipped_weapon == "IRON SWORD":

                self.attack_damage = (
                    self.base_attack_damage + 10
                )

            else:

                self.attack_damage = (
                    self.base_attack_damage
                )

            # Hoi day mau va nang luong khi len cap
            self.hp = self.max_hp
            self.mp = self.max_mp

            self.level_up_timer = 3.0

            print(f"Alex đã lên cấp {self.level}!")   
    # Trang bi va thao kiem sat
    def toggle_weapon(self, inventory):

        if self.hp <= 0:
            return "Nhân vật đã tử trận!"

        # Thao kiem sat
        if self.equipped_weapon == "IRON SWORD":

            self.equipped_weapon = None

            self.attack_damage = self.base_attack_damage

            return "Đã tháo kiếm sắt!"

        # Kiem tra kiem trong kho
        if inventory.get("IRON SWORD", 0) <= 0:

            return "Bạn chưa có kiếm sắt!"

        # Trang bi kiem sat
        self.equipped_weapon = "IRON SWORD"

        self.attack_damage = self.base_attack_damage + 10

        return "Đã trang bị kiếm sắt! Sát thương +10"
        # Kich hoat hieu ung chem kiem
    def start_slash(self, enemy, damage):

        if self.equipped_weapon != "IRON SWORD":
            return

        self.slash_timer = self.slash_duration

        direction = enemy.position - self.position

        if direction.length_squared() > 0:

            self.slash_direction = direction.normalize()

        else:

            self.slash_direction = self.facing.copy()

        self.damage_amount = damage

        self.damage_position = enemy.position.copy()
    # Cap nhat nhan vat
    def update(self, dt, bounds):
        self.alex_combat.advance_reaction(dt)
        self.alex_combat.observe_player(self)
        # Day 16: capture movement for visual animation only
        position_before_animation = self.position.copy()
        dash_before_animation = self.dash_timer > 0
        # Cap nhat hieu ung hoi mau
        self.heal_timer = max(0, self.heal_timer - dt)
        self.energy_timer = max(0, self.energy_timer - dt)
        self.level_up_timer = max(0, self.level_up_timer - dt)
        self.slash_timer = max(0, self.slash_timer - dt)
        self.dash_cooldown = max(
            0,
            self.dash_cooldown - dt
        )

        direction = self.get_direction()

        if direction.length_squared() > 0:
            self.facing = direction.copy()

        if self.dash_timer > 0:

            self.position += (
                self.dash_direction
                * self.dash_speed
                * dt
            )

            self.dash_timer = max(
                0,
                self.dash_timer - dt
            )

        else:

            self.position += (
                direction * self.speed * dt
            )

            # Hoi nang luong
            self.mp = min(
                self.max_mp,
                self.mp + 12 * dt
            )

        # Gioi han khu vuc di chuyen
        self.position.x = max(
            bounds.left + self.radius,
            min(
                bounds.right - self.radius,
                self.position.x
            )
        )

        self.position.y = max(
            bounds.top + self.radius,
            min(
                bounds.bottom - self.radius,
                self.position.y
            )
        )


        if self.alex_animator is not None:
            moved = (self.position - position_before_animation).length_squared() > 0.000001
            self.alex_combat.update(
                self.alex_animator, self.alex_motion, dt, moved, dash_before_animation,
                self.facing, self.dash_direction
            )

    # Ve nhan vat
    def draw(self, screen, font):
        self.alex_combat.observe_player(self)

        x = int(self.position.x)
        y = int(self.position.y)

        # Hieu ung hoi mau
        if self.heal_timer > 0:

            progress = 1.0 - self.heal_timer

            radius = int(30 + progress * 35)

            # Vong sang xanh la
            pygame.draw.circle(
                screen,
                (80, 255, 120),
                (x, y),
                radius,
                3
            )

            pygame.draw.circle(
                screen,
                (170, 255, 190),
                (x, y),
                radius + 8,
                1
            )

            # Cac dau cong hoi mau
            for dx, dy in (
                (-35, -25),
                (35, -25),
                (-40, 15),
                (40, 15)
            ):

                px = x + dx
                py = y + dy - int(progress * 20)

                pygame.draw.line(
                    screen,
                    (150, 255, 170),
                    (px - 5, py),
                    (px + 5, py),
                    3
                )

                pygame.draw.line(
                    screen,
                    (150, 255, 170),
                    (px, py - 5),
                    (px, py + 5),
                    3
                )

            # Chu hoi mau bay len
            heal_text = font.render(
                f"+{self.heal_amount:.0f} HP",
                True,
                (100, 255, 140)
            )

            heal_rect = heal_text.get_rect(
                center=(
                    x,
                    y - 50 - int(progress * 40)
                )
            )

            screen.blit(heal_text, heal_rect)

        # Hieu ung hoi nang luong
        if self.energy_timer > 0:

            progress = 1.0 - self.energy_timer

            radius = int(30 + progress * 35)

            pygame.draw.circle(
                screen,
                (50, 180, 255),
                (x, y),
                radius,
                3
            )

            pygame.draw.circle(
                screen,
                (150, 230, 255),
                (x, y),
                radius + 8,
                1
            )

            # Cac tia dien nang luong
            for dx, dy in (
                (-35, -25),
                (35, -25),
                (-40, 15),
                (40, 15)
            ):

                px = x + dx
                py = y + dy - int(progress * 20)

                pygame.draw.lines(
                    screen,
                    (150, 230, 255),
                    False,
                    [
                        (px + 3, py - 9),
                        (px - 4, py),
                        (px + 4, py),
                        (px - 3, py + 9)
                    ],
                    3
                )

            # Chu nang luong bay len
            energy_text = font.render(
                f"+{self.energy_amount:.0f} MP",
                True,
                (100, 210, 255)
            )

            energy_rect = energy_text.get_rect(
                center=(
                    x,
                    y - 80 - int(progress * 40)
                )
            )

            screen.blit(energy_text, energy_rect)
        # Bong nhan vat
        pygame.draw.ellipse(
            screen,
            (65, 60, 43),
            (x - 22, y + 9, 44, 16)
        )

        # Hieu ung luot nhanh
        if self.dash_timer > 0:

            pygame.draw.circle(
                screen,
                (90, 210, 255),
                (x, y),
                28,
                3
            )

        if self.alex_animator is not None:
            self.alex_combat.draw_character(
                screen, self.alex_animator, (x, y - 8),
                self.equipped_weapon == "IRON SWORD"
            )
        else:
            # Than nhan vat
            pygame.draw.circle(
                screen,
                (44, 63, 46),
                (x, y),
                self.radius
            )

            pygame.draw.circle(
                screen,
                (175, 183, 140),
                (x, y),
                self.radius,
                2
            )

            # Dau nhan vat
            pygame.draw.circle(
                screen,
                (220, 185, 145),
                (x, y - 5),
                10
            )

        
        # Ve vu khi theo huong nhin
        if (self.equipped_weapon == "IRON SWORD"
                and not self.alex_combat.uses_baked_weapon(self.alex_animator)):

            sword_pose = self.alex_combat.sword_pose(self.alex_animator)
            direction = self.facing.normalize()
            if sword_pose is not None:
                direction = pygame.Vector2(sword_pose[0])
            side = pygame.Vector2(
                -direction.y, direction.x
            )

            # Vi tri tay cam kiem
            hand = self.position + direction * 18
            if sword_pose is not None:
                hand = self.position + pygame.Vector2(sword_pose[1])

            # Luoi kiem
            blade_start = hand + direction * 12
            blade_end = hand + direction * 45
            tip = hand + direction * 55

            pygame.draw.polygon(
                screen,
                (210, 225, 235),
                [
                    blade_start + side * 5,
                    blade_end + side * 5,
                    tip,
                    blade_end - side * 5,
                    blade_start - side * 5
                ]
            )

            # Duong sang tren luoi kiem
            pygame.draw.line(
                screen,
                (255, 255, 255),
                blade_start,
                tip,
                2
            )

            # Chan bao ve tay
            pygame.draw.line(
                screen,
                (220, 180, 70),
                blade_start + side * 10,
                blade_start - side * 10,
                5
            )

            # Can kiem
            pygame.draw.line(
                screen,
                (110, 70, 40),
                hand,
                blade_start,
                6
            )

        elif (self.equipped_weapon != "IRON SWORD"
                and self.alex_animator is None):

            # Chi bao huong nhin mac dinh
            front = self.position + self.facing * 25

            pygame.draw.line(
                screen,
                (245, 220, 145),
                (x, y),
                (int(front.x), int(front.y)),
                4
            )



        # Hieu ung chem kiem
        if self.slash_timer > 0:

            progress = 1.0 - (
                self.slash_timer / self.slash_duration
            )

            radius = 65 + progress * 20

            sweep = -60 + progress * 120

            outer_points = []
            inner_points = []

            for angle in range(-55, 56, 5):

                direction = self.slash_direction.rotate(
                    angle + sweep
                )

                outer = self.position + direction * radius

                inner = self.position + direction * (
                    radius - 18
                )

                outer_points.append(
                    (int(outer.x), int(outer.y))
                )

                inner_points.append(
                    (int(inner.x), int(inner.y))
                )

            pygame.draw.polygon(
                screen,
                (255, 225, 140),
                outer_points + inner_points[::-1]
            )

            pygame.draw.lines(
                screen,
                (255, 255, 230),
                False,
                outer_points,
                3
            )

            # Tia sang khi danh trung
            for angle in range(0, 360, 45):

                ray = pygame.Vector2(1, 0).rotate(angle)

                start = self.damage_position + ray * 15

                end = self.damage_position + ray * (
                    25 + progress * 20
                )

                pygame.draw.line(
                    screen,
                    (255, 235, 150),
                    start,
                    end,
                    2
                )

            # Hien thi sat thuong bay len
            damage_text = font.render(
                f"-{self.damage_amount:.0f}",
                True,
                (255, 70, 50)
            )

            damage_rect = damage_text.get_rect(
                center=(
                    int(self.damage_position.x),
                    int(self.damage_position.y - 55 - progress * 35)
                )
            )

            screen.blit(damage_text, damage_rect)

        # Mui ten chi duong GPS
        if self.gps_active:

            gps_direction = (
                self.gps_target - self.position
            )

            distance = gps_direction.length()

            if distance > 35:

                direction = gps_direction.normalize()

                side = pygame.Vector2(
                    -direction.y,
                    direction.x
                )

                arrow_start = self.position + direction * 35

                arrow_tip = self.position + direction * 65

                arrow_base = arrow_tip - direction * 18

                pygame.draw.line(
                    screen,
                    (100, 255, 100),
                    arrow_start,
                    arrow_base,
                    4
                )

                pygame.draw.polygon(
                    screen,
                    (100, 255, 100),
                    [
                        arrow_tip,
                        arrow_base + side * 10,
                        arrow_base - side * 10
                    ]
                )

                gps_text = font.render(
                    f"GPS: {distance:.0f} px",
                    True,
                    (100, 255, 100)
                )

            else:

                gps_text = font.render(
                    "Đã đến mục tiêu!",
                    True,
                    (100, 255, 100)
                )

            gps_rect = gps_text.get_rect(
                center=(x, y - 40)
            )

            screen.blit(gps_text, gps_rect)
        # Hieu ung len cap
        if self.level_up_timer > 0:

            pulse = 35 + (pygame.time.get_ticks() % 600) // 30

            pygame.draw.circle(
                screen,
                (255, 215, 60),
                (x, y),
                pulse,
                3
            )

            pygame.draw.circle(
                screen,
                (255, 240, 150),
                (x, y),
                28,
                2
            )

            level_text = font.render(
                f"LEVEL UP! - Cấp {self.level}",
                True,
                (255, 215, 60)
            )

            level_rect = level_text.get_rect(
                center=(x, y - 85)
            )

            screen.blit(level_text, level_rect)
        # Ten nhan vat
        name_surface = font.render(
            self.name,
            True,
            (255, 255, 255)
        )

        name_rect = name_surface.get_rect(
            center=(x, y + 34)
        )

        screen.blit(
            name_surface,
            name_rect
        )
