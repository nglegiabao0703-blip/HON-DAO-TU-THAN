
import pygame
import time
from crab_boss_animation import CrabVisual, draw_crab
from wolf_boss_animation import WolfVisual, draw_wolf_boss
from mutant_boss_animation import MutantVisual, draw_mutant_sprite
from titan_boss_animation import TitanVisual, draw_titan_sprite
from day17_balance import apply_boss_profile, apply_rage_profile, SLAM_WARNING, DASH_WARNING, ORB_WARNING


class Enemy:

    def __init__(self, x, y, enemy_type="crab"):
    
        self.enemy_type = enemy_type

        # Chi so theo loai quai vat
        if self.enemy_type == "wolf":

            self.name = "Sói đột biến"
            self.max_hp = 100
            self.damage = 12
            self.speed = 145
            self.radius = 28
            self.exp_reward = 100
        elif self.enemy_type == "mutant":
    
            self.name = "Người đột biến X-09"
            self.max_hp = 300
            self.damage = 20
            self.speed = 110
            self.radius = 42
            self.exp_reward = 250
            # Ky nang dap mat dat
            self.slam_cooldown = 3.0
            self.slam_warning = 0.0
            self.slam_flash = 0.0
            self.slam_radius = 150
            self.slam_damage = 30
            self.enraged = False
        elif self.enemy_type == "titan":

            self.name = "TITAN Ω"
            self.max_hp = 600
            self.damage = 25
            self.speed = 130
            self.radius = 55
            self.exp_reward = 500

            # Ky nang dap mat dat
            self.slam_cooldown = 3.0
            self.slam_warning = 0.0
            self.slam_flash = 0.0
            self.slam_radius = 180
            self.slam_damage = 45
            # Ky nang lao nhanh cua TITAN
            self.dash_cooldown = 4.0
            self.dash_warning = 0.0
            self.dash_active = False
            self.dash_speed = 550
            self.dash_damage = 35
            self.dash_target = None
            self.dash_hit = False
            # Ky nang cau nang luong
            self.orb_cooldown = 3.0
            self.orb_warning = 0.0
            self.orb_speed = 420
            self.orb_damage = 30
            self.orb_radius = 18
            self.orb_position = None
            self.orb_direction = pygame.Vector2(1, 0)
            self.orb_life = 0.0
            # Che do cuong no
            self.enraged = False
        else:

            self.name = "Cua đột biến"
            self.max_hp = 45
            self.damage = 8
            self.speed = 90
            self.radius = 24
            self.exp_reward = 50

        apply_boss_profile(self)
        self.hp = self.max_hp
        self.exp_given = False

        self.position = pygame.Vector2(x, y)

        self.attack_timer = 0
        self.hit_timer = 0

        self.last_player_attack = float("-inf")

        self.alive = True
        if self.enemy_type == "crab":
            self._crab_visual = CrabVisual()
        elif self.enemy_type == "wolf":
            self._wolf_visual = WolfVisual()
        elif self.enemy_type == "mutant":
            self._mutant_visual = MutantVisual()
        elif self.enemy_type == "titan":
            self._titan_visual = TitanVisual()

    # =====================================
    # QUÁI VẬT TRUY ĐUỔI NHÂN VẬT
    # =====================================

    def update(self, dt, player,
               speed_multiplier=1.0,
               shield_active=False):
        if self.enemy_type != "titan" or not self.alive or player.hp <= 0:
            return self._update_combat(dt, player, speed_multiplier, shield_active)
        previous = self._titan_visual.snapshot(self)
        result = self._update_combat(dt, player, speed_multiplier, shield_active)
        self._titan_visual.step(dt, self, player, previous)
        return result

    def _update_combat(self, dt, player,
                       speed_multiplier=1.0,
                       shield_active=False):
        self.shield_blocked = False
        if not self.alive or player.hp <= 0:
            return
        if self.enemy_type == "crab":
            crab_before = self.position.copy()
            crab_attack_before = self.attack_timer
        elif self.enemy_type == "wolf":
            wolf_before = self.position.copy()
            wolf_attack_before = self.attack_timer
        elif self.enemy_type == "mutant":
            mutant_before = self.position.copy()
            mutant_attack_before = self.attack_timer
        # Ky nang rieng cua TITAN OMEGA
        if self.enemy_type == "titan":
            # Che do cuong no cua TITAN
            if not self.enraged and self.hp < self.max_hp * 0.3:

                self.enraged = True

                apply_rage_profile(self)

                print("CẢNH BÁO: TITAN OMEGA CUỒNG NỘ!")
            # Cau nang luong bay doc lap
            self.update_titan_orb_flight(
                dt, player, shield_active
            )

            if player.hp <= 0:
                return

            skill_busy = False

            # Uu tien ky nang dang thuc hien
            if self.orb_warning > 0:

                skill_busy = self.update_titan_orb_cast(
                    dt, player
                )

            elif self.dash_warning > 0 or self.dash_active:

                skill_busy = self.update_titan_dash(
                    dt, player, shield_active
                )

            else:

                skill_busy = self.update_titan_slam(
                    dt, player, shield_active
                )

                if not skill_busy:

                    skill_busy = self.update_titan_dash(
                        dt, player, shield_active
                    )

                if not skill_busy:

                    skill_busy = self.update_titan_orb_cast(
                        dt, player
                    )

            if skill_busy:

                self.attack_timer = max(
                    0, self.attack_timer - dt
                )

                self.hit_timer = max(
                    0, self.hit_timer - dt
                )

                return
                # Kich hoat ky nang rieng cua Boss X-09
        if self.enemy_type == "mutant":

            # Che do cuong no cua Boss
            if not self.enraged and self.hp < self.max_hp * 0.3:

                self.enraged = True
                apply_rage_profile(self)

                print("CẢNH BÁO: BOSS X-09 CUỒNG NỘ!")

            if self.update_slam(dt, player, shield_active):

                self.attack_timer = max(
                    0, self.attack_timer - dt
                )

                self.hit_timer = max(
                    0, self.hit_timer - dt
                )

                self._mutant_visual.step(dt, self, player, mutant_before, mutant_attack_before)
                return
        self.attack_timer = max(
            0, self.attack_timer - dt
        )

        self.hit_timer = max(
            0, self.hit_timer - dt
        )

        direction = (
            player.position - self.position
        )

        distance = direction.length()

        contact_distance = (
            self.radius + player.radius
        )

        # Tốc độ khi chịu kỹ năng làm chậm
        current_speed = (
            self.speed * speed_multiplier
        )

        # Truy đuổi nhân vật
        if distance > contact_distance:

            direction = direction.normalize()

            move_distance = min(
                current_speed * dt,
                distance - contact_distance
            )

            self.position += (
                direction * move_distance
            )

        # Tính lại khoảng cách
        distance = self.position.distance_to(
            player.position
        )

        # Quái vật tấn công
        if distance <= contact_distance + 2:

            if self.attack_timer <= 0:

                # Kiểm tra khiên năng lượng
                if shield_active:

                    print("Khiên đã chặn sát thương!")
                    self.shield_blocked = True
                else:

                    player.hp = max(
                        0,
                        player.hp - self.damage
                    )

                    print(
                        f"Alex mất {self.damage} máu!"
                    )

                self.attack_timer = 1.0

        if self.enemy_type == "crab":
            delta = player.position - self.position
            self._crab_visual.step(
                dt, delta.x, delta.y, self.position.distance_to(crab_before),
                crab_attack_before, self.attack_timer,
                distance <= contact_distance + 2
            )
        elif self.enemy_type == "wolf":
            delta = player.position - self.position
            self._wolf_visual.step(
                dt, delta.x, delta.y, self.position.distance_to(wolf_before),
                wolf_attack_before, self.attack_timer,
                distance <= contact_distance + 2
            )
        elif self.enemy_type == "mutant":
            self._mutant_visual.step(dt, self, player, mutant_before, mutant_attack_before)

    # =====================================
    # NHÂN VẬT TẤN CÔNG QUÁI VẬT
    # =====================================

    def try_attack(self, player):

        if not self.alive or player.hp <= 0:
            return False

        now = time.monotonic()

        # Hồi chiêu đòn đánh thường
        if now - self.last_player_attack < 0.5:
            return False

        self.last_player_attack = now

        distance = self.position.distance_to(
            player.position
        )

        # Kiểm tra phạm vi tấn công
        if distance > 100:

            print("Quái vật ở quá xa!")

            return False

        old_hp = self.hp

        self.take_damage(player.attack_damage)

        actual_damage = old_hp - self.hp

        player.start_slash(self, actual_damage)

        return True

    # =====================================
    # QUÁI VẬT NHẬN SÁT THƯƠNG
    # =====================================

    def take_damage(self, damage):

        if not self.alive:
            return

        self.hp = max(
            0,
            self.hp - damage
        )

        self.hit_timer = 0.2

        print(
            f"{self.name} mất {damage} máu"
        )

        if self.hp <= 0:

            self.alive = False

            print(f"Đã tiêu diệt {self.name}!")

        if self.enemy_type == "crab":
            self._crab_visual.damaged(self.alive)
        elif self.enemy_type == "wolf":
            self._wolf_visual.damaged(self.alive)
        elif self.enemy_type == "mutant":
            self._mutant_visual.damaged(self.alive)
        elif self.enemy_type == "titan":
            self._titan_visual.damaged(self.alive)

    # =====================================
    # VẼ QUÁI VẬT
    # =====================================
    # Ve soi dot bien
    def draw_wolf(self, screen, font):

        if not self.alive:
            return

        x = int(self.position.x)
        y = int(self.position.y)

        body_color = (
            (200, 150, 150)
            if self.hit_timer > 0
            else (95, 105, 100)
        )

        # Bong quai vat
        pygame.draw.ellipse(
            screen,
            (20, 30, 23),
            (x - 42, y + 15, 84, 20)
        )

        # Duoi soi
        pygame.draw.polygon(
            screen,
            (70, 80, 75),
            [
                (x - 25, y),
                (x - 53, y - 18),
                (x - 45, y + 8),
                (x - 25, y + 15)
            ]
        )

        # Chan soi
        for offset in (-22, 18):

            pygame.draw.line(
                screen,
                (55, 65, 60),
                (x + offset, y + 8),
                (x + offset - 5, y + 27),
                9
            )

        # Than soi
        pygame.draw.ellipse(
            screen,
            body_color,
            (x - 36, y - 20, 72, 42)
        )

        # Tai soi
        pygame.draw.polygon(
            screen,
            (65, 75, 70),
            [
                (x + 9, y - 16),
                (x + 10, y - 40),
                (x + 25, y - 22)
            ]
        )

        pygame.draw.polygon(
            screen,
            (65, 75, 70),
            [
                (x + 25, y - 20),
                (x + 40, y - 40),
                (x + 42, y - 12)
            ]
        )

        # Dau soi
        pygame.draw.polygon(
            screen,
            body_color,
            [
                (x + 8, y - 18),
                (x + 30, y - 23),
                (x + 43, y - 8),
                (x + 53, y + 5),
                (x + 35, y + 15),
                (x + 15, y + 6)
            ]
        )

        # Mui soi
        pygame.draw.circle(
            screen,
            (25, 30, 28),
            (x + 48, y + 3),
            5
        )

        # Mat do
        pygame.draw.circle(
            screen,
            (255, 45, 45),
            (x + 28, y - 10),
            4
        )

        # Rang nanh
        pygame.draw.polygon(
            screen,
            (245, 240, 210),
            [
                (x + 35, y + 8),
                (x + 40, y + 18),
                (x + 44, y + 8)
            ]
        )

        # Thanh mau
        bar_width = 90

        ratio = max(
            0, self.hp / self.max_hp
        )

        pygame.draw.rect(
            screen,
            (45, 30, 30),
            (x - 45, y - 58, bar_width, 8)
        )

        pygame.draw.rect(
            screen,
            (220, 40, 40),
            (
                x - 45,
                y - 58,
                int(bar_width * ratio),
                8
            )
        )

        # Ten quai vat
        name_surface = font.render(
            self.name,
            True,
            (255, 255, 255)
        )

        name_rect = name_surface.get_rect(
            center=(x, y - 74)
        )

        screen.blit(name_surface, name_rect)
    # Xu ly ky nang dap mat dat cua Boss
    def update_slam(self, dt, player, shield_active):

        if not self.alive or player.hp <= 0:
            return False

        self.slam_cooldown = max(
            0, self.slam_cooldown - dt
        )

        self.slam_flash = max(
            0, self.slam_flash - dt
        )

        distance = self.position.distance_to(
            player.position
        )

        # Boss dang tu luc
        if self.slam_warning > 0:

            self.slam_warning = max(
                0, self.slam_warning - dt
            )

            # Ket thuc tu luc va dap dat
            if self.slam_warning <= 0:

                self.slam_flash = 0.5
                self.slam_impact_position = self.position.copy()
                self.slam_cooldown = 3.0 if self.enraged else 5.0

                print("Boss X-09 đập mặt đất!")

                if distance <= self.slam_radius:

                    if shield_active:

                        print("Khiên đã chặn đòn Boss!")
                        self.shield_blocked = True
                    else:

                        player.hp = max(
                            0,
                            player.hp - self.slam_damage
                        )

                        print(
                            f"Alex mất {self.slam_damage} HP!"
                        )

                else:

                    print("Alex đã né được kỹ năng Boss!")

            return True

        # Bat dau tu luc
        if (
            self.slam_cooldown <= 0
            and distance <= self.slam_radius
        ):

            self.slam_warning = SLAM_WARNING

            print("CẢNH BÁO: Boss đang tụ lực!")

            return True

        return False
    # Ve Boss nguoi dot bien X-09
    def draw_mutant(self, screen, font):

        if not self.alive:
            return

        x = int(self.position.x)
        y = int(self.position.y)
        # Vong canh bao khi Boss tu luc
        if self.slam_warning > 0:

            pygame.draw.circle(
                screen,
                (255, 215, 50),
                (x, y),
                self.slam_radius,
                3
            )

            charge_ratio = max(
                0, min(1, 1.0 - self.slam_warning / SLAM_WARNING)
            )

            inner_radius = int(
                20 + (self.slam_radius - 20)
                * charge_ratio
            )

            pygame.draw.circle(
                screen,
                (255, 180, 40),
                (x, y),
                inner_radius,
                2
            )

            warning_text = font.render(
                "CẢNH BÁO: ĐẬP ĐẤT!",
                True,
                (255, 220, 60)
            )

            screen.blit(
                warning_text,
                warning_text.get_rect(
                    center=(x, y + 65)
                )
            )

        # Hieu ung song xung kich
        if self.slam_flash > 0:

            impact_x = int(self.slam_impact_position.x)
            impact_y = int(self.slam_impact_position.y)

            progress = max(
                0, min(1, 1.0 - self.slam_flash / 0.5)
            )

            wave_radius = int(
                20 + (self.slam_radius - 20) * progress
            )

            pygame.draw.circle(
                screen,
                (255, 65, 45),
                (impact_x, impact_y),
                self.slam_radius,
                4
            )

            pygame.draw.circle(
                screen,
                (255, 150, 50),
                (impact_x, impact_y),
                wave_radius,
                5
            )
        if draw_mutant_sprite(self, screen, font):
            return
        # Bong Boss
        pygame.draw.ellipse(
            screen, (20, 30, 20),
            (x - 45, y + 30, 90, 22)
        )

        # Vong nang luong dot bien
        pulse = 48 + (
            pygame.time.get_ticks() % 800
        ) // 80

        pygame.draw.circle(
            screen, (100, 180, 55),
            (x, y), pulse, 2
        )

        body_color = (100, 135, 65)
        if self.enraged:
            body_color = (200, 65, 45)

        if self.hit_timer > 0:
            body_color = (210, 240, 150)

        # Hai chan
        pygame.draw.rect(
            screen, (55, 65, 45),
            (x - 28, y + 15, 22, 30),
            border_radius=5
        )

        pygame.draw.rect(
            screen, (55, 65, 45),
            (x + 6, y + 15, 22, 30),
            border_radius=5
        )

        # Hai canh tay
        for side in (-1, 1):

            pygame.draw.line(
                screen,
                body_color,
                (x + side * 22, y - 15),
                (x + side * 43, y + 18),
                18
            )

            pygame.draw.circle(
                screen,
                (85, 115, 50),
                (x + side * 43, y + 18),
                13
            )

            pygame.draw.circle(
                screen,
                (170, 255, 65),
                (x + side * 32, y - 3),
                5
            )

        # Than Boss
        pygame.draw.ellipse(
            screen,
            body_color,
            (x - 30, y - 27, 60, 65)
        )

        pygame.draw.ellipse(
            screen,
            (45, 60, 35),
            (x - 30, y - 27, 60, 65),
            3
        )

        # Dau Boss
        pygame.draw.rect(
            screen,
            body_color,
            (x - 19, y - 51, 38, 38),
            border_radius=12
        )

        # Mat phat sang
        for side in (-1, 1):

            pygame.draw.circle(
                screen,
                (180, 255, 60),
                (x + side * 9, y - 37),
                5
            )

        # Mieng
        pygame.draw.line(
            screen, (35, 45, 25),
            (x - 9, y - 24),
            (x + 9, y - 24), 4
        )

        # Loi nang luong tren nguc
        pygame.draw.polygon(
            screen,
            (180, 255, 65),
            [
                (x, y - 17),
                (x + 9, y),
                (x, y + 17),
                (x - 9, y)
            ]
        )

        # Thanh mau Boss
        bar_width = 120
        ratio = max(0, self.hp / self.max_hp)

        pygame.draw.rect(
            screen,
            (55, 30, 30),
            (x - 60, y - 72, bar_width, 10)
        )

        pygame.draw.rect(
            screen,
            (220, 45, 45),
            (
                x - 60,
                y - 72,
                int(bar_width * ratio),
                10
            )
        )

        pygame.draw.rect(
            screen,
            (230, 210, 150),
            (x - 60, y - 72, bar_width, 10),
            1
        )

        # Ten Boss
        name_surface = font.render(
            self.name,
            True,
            (255, 215, 100)
        )

        screen.blit(
            name_surface,
            name_surface.get_rect(
                center=(x, y - 90)
            )
        )
    def update_titan_slam(self, dt, player, shield_active):
    
        if not self.alive or player.hp <= 0:
            return False

        self.slam_flash = max(
            0, self.slam_flash - dt
        )

        self.slam_cooldown = max(
            0, self.slam_cooldown - dt
        )

        distance = self.position.distance_to(
            player.position
        )

        # Boss dang tu luc
        if self.slam_warning > 0:

            self.slam_warning = max(
                0, self.slam_warning - dt
            )

            # Ket thuc tu luc
            if self.slam_warning <= 0:

                self.slam_flash = 0.5
                self.slam_cooldown = 3.0 if self.enraged else 5.0

                self.slam_impact_position = (
                    self.position.copy()
                )

                print("TITAN OMEGA đập mặt đất!")

                if distance <= self.slam_radius:

                    if shield_active:

                        print("Khiên đã chặn đòn TITAN!")
                        self.shield_blocked = True

                    else:

                        player.hp = max(
                            0,
                            player.hp - self.slam_damage
                        )

                        print(
                            f"Alex mất {self.slam_damage} HP!"
                        )

                else:

                    print("Alex đã né được đòn TITAN!")

            return True

        # Bat dau tu luc
        if (
            self.slam_cooldown <= 0
            and distance <= self.slam_radius
        ):

            self.slam_warning = SLAM_WARNING

            print("CẢNH BÁO: TITAN đang tụ lực!")

            return True

        return False
    def update_titan_dash(self, dt, player, shield_active):
    
        if not self.alive or player.hp <= 0:
            return False

        # Boss dang lao nhanh
        if self.dash_active:

            old_position = self.position.copy()
            direction = self.dash_target - self.position
            distance = direction.length()

            if distance > 0:

                step = min(
                    self.dash_speed * dt,
                    distance
                )

                self.position += (
                    direction.normalize() * step
                )

            # Kiem tra va cham tren duong lao
            movement = self.position - old_position

            if movement.length_squared() > 0:

                t = (
                    (player.position - old_position)
                    .dot(movement)
                    / movement.length_squared()
                )

                t = max(0, min(1, t))

                closest = old_position + movement * t

            else:

                closest = old_position

            hit_distance = (
                self.radius + player.radius + 2
            )

            if (
                not self.dash_hit
                and closest.distance_to(player.position)
                <= hit_distance
            ):

                self.dash_hit = True

                if shield_active:

                    print("Khiên đã chặn đòn lao nhanh!")
                    self.shield_blocked = True

                else:

                    player.hp = max(
                        0,
                        player.hp - self.dash_damage
                    )

                    print(
                        f"Alex mất {self.dash_damage} HP!"
                    )

            # Ket thuc lao nhanh
            if self.position.distance_to(
                self.dash_target
            ) <= 1:

                self.dash_active = False
                self.dash_cooldown = 4.0 if self.enraged else 7.0

                if not self.dash_hit:
                    print("Alex đã né được đòn lao nhanh!")

            return True

        # Boss dang canh bao
        if self.dash_warning > 0:

            self.dash_warning = max(
                0, self.dash_warning - dt
            )

            if self.dash_warning <= 0:

                self.dash_active = True
                self.dash_hit = False

                print("TITAN OMEGA LAO NHANH!")

            return True

        # Giam thoi gian hoi chieu
        self.dash_cooldown = max(
            0, self.dash_cooldown - dt
        )

        distance = self.position.distance_to(
            player.position
        )

        # Bat dau ky nang
        if (
            self.dash_cooldown <= 0
            and self.slam_flash <= 0
            and 210 <= distance <= 420
        ):

            direction = (
                player.position - self.position
            ).normalize()

            stop_distance = (
                self.radius + player.radius
            )

            self.dash_target = (
                player.position
                - direction * stop_distance
            )

            self.dash_warning = DASH_WARNING

            print("CẢNH BÁO: TITAN chuẩn bị lao nhanh!")

            return True

        return False
    def update_titan_orb_cast(self, dt, player):
    
        # Boss dang tu nang luong
        if self.orb_warning > 0:

            self.orb_warning = max(
                0, self.orb_warning - dt
            )

            if self.orb_warning <= 0:

                self.orb_position = (
                    self.position.copy()
                )

                self.orb_life = 2.0
                self.orb_cooldown = 4.0 if self.enraged else 6.0

                print("TITAN PHÓNG CẦU NĂNG LƯỢNG!")

            return True

        distance = self.position.distance_to(
            player.position
        )

        # Bat dau tu nang luong
        if (
            self.orb_cooldown <= 0
            and self.orb_position is None
            and self.slam_flash <= 0
            and 230 <= distance <= 650
        ):

            self.orb_direction = (
                player.position - self.position
            ).normalize()

            self.orb_warning = ORB_WARNING

            print("CẢNH BÁO: TITAN đang tụ năng lượng!")

            return True

        return False


    def update_titan_orb_flight(
        self, dt, player, shield_active
    ):

        self.orb_cooldown = max(
            0, self.orb_cooldown - dt
        )

        if self.orb_position is None:
            return

        # Di chuyen cau nang luong
        old_position = self.orb_position.copy()

        flight_dt = min(dt, self.orb_life)

        self.orb_position += (
            self.orb_direction
            * self.orb_speed
            * flight_dt
        )

        self.orb_life -= flight_dt

        # Kiem tra va cham tren duong bay
        movement = (
            self.orb_position - old_position
        )

        if movement.length_squared() > 0:

            t = (
                (player.position - old_position)
                .dot(movement)
                / movement.length_squared()
            )

            t = max(0, min(1, t))

            closest = old_position + movement * t

        else:

            closest = old_position

        hit_distance = (
            self.orb_radius + player.radius
        )

        if closest.distance_to(
            player.position
        ) <= hit_distance:

            if shield_active:

                print("Khiên đã chặn cầu năng lượng!")
                self.shield_blocked = True

            else:

                player.hp = max(
                    0,
                    player.hp - self.orb_damage
                )

                print(
                    f"Alex mất {self.orb_damage} HP!"
                )

            # Bien mat sau khi trung Alex
            self.orb_position = None
            self.orb_life = 0.0

            return

        # Bien mat khi het thoi gian bay
        if self.orb_life <= 0:

            self.orb_position = None
            self.orb_life = 0.0
    def draw_titan(self, screen, font):
    
        if not self.alive:
            return

        x = int(self.position.x)
        y = int(self.position.y)
        # Hieu ung tu nang luong
        if self.orb_warning > 0:

            target = (
                self.position
                + self.orb_direction * 650
            )

            pygame.draw.line(
                screen,
                (255, 160, 40),
                (x, y),
                (int(target.x), int(target.y)),
                3
            )

            charge_radius = int(
                20 + (1 - self.orb_warning / ORB_WARNING) * 35
            )

            pygame.draw.circle(
                screen,
                (255, 180, 50),
                (x, y),
                charge_radius,
                4
            )

            warning_text = font.render(
                "CẢNH BÁO: CẦU NĂNG LƯỢNG!",
                True,
                (255, 180, 50)
            )

            screen.blit(
                warning_text,
                warning_text.get_rect(
                    center=(x, y - 155)
                )
            )

        # Ve cau nang luong dang bay
        if self.orb_position is not None:

            ox = int(self.orb_position.x)
            oy = int(self.orb_position.y)

            pygame.draw.circle(
                screen,
                (135, 45, 25),
                (ox, oy),
                self.orb_radius + 10
            )

            pygame.draw.circle(
                screen,
                (255, 75, 25),
                (ox, oy),
                self.orb_radius + 4
            )

            pygame.draw.circle(
                screen,
                (255, 155, 45),
                (ox, oy),
                self.orb_radius
            )

            pygame.draw.circle(
                screen,
                (255, 240, 160),
                (ox, oy),
                self.orb_radius // 2
            )
        # Canh bao duong lao cua TITAN
        if self.dash_warning > 0:

            target = (
                int(self.dash_target.x),
                int(self.dash_target.y)
            )

            pygame.draw.line(
                screen,
                (140, 65, 25),
                (x, y),
                target,
                50
            )

            pygame.draw.line(
                screen,
                (255, 215, 50),
                (x, y),
                target,
                4
            )

            pygame.draw.circle(
                screen,
                (255, 100, 40),
                target,
                self.radius,
                3
            )

            dash_text = font.render(
                "CẢNH BÁO: LAO NHANH!",
                True,
                (255, 200, 50)
            )

            screen.blit(
                dash_text,
                dash_text.get_rect(
                    center=(x, y - 155)
                )
            )

        # Hieu ung khi Boss lao nhanh
        if self.dash_active:

            for radius in (65, 80, 95):

                pygame.draw.circle(
                    screen,
                    (255, 110, 35),
                    (x, y),
                    radius,
                    3
                )
        # Vong canh bao dap dat
        if self.slam_warning > 0:

            pygame.draw.circle(
                screen,
                (255, 220, 50),
                (x, y),
                self.slam_radius,
                4
            )

            warning_radius = int(
                self.slam_radius
                * max(0, min(1, self.slam_warning / SLAM_WARNING))
            )

            pygame.draw.circle(
                screen,
                (255, 150, 30),
                (x, y),
                max(1, warning_radius),
                3
            )

            warning_text = font.render(
                "CẢNH BÁO: ĐẬP ĐẤT!",
                True,
                (255, 220, 50)
            )

            screen.blit(
                warning_text,
                warning_text.get_rect(
                    center=(x, y - 155)
                )
            )

        # Song xung kich sau khi dap dat
        if self.slam_flash > 0:

            impact_x = int(
                self.slam_impact_position.x
            )

            impact_y = int(
                self.slam_impact_position.y
            )

            wave_radius = max(
                1,
                int(
                    self.slam_radius
                    * (1 - self.slam_flash / 0.5)
                )
            )

            pygame.draw.circle(
                screen,
                (255, 55, 35),
                (impact_x, impact_y),
                self.slam_radius,
                5
            )

            pygame.draw.circle(
                screen,
                (255, 170, 50),
                (impact_x, impact_y),
                wave_radius,
                6
            )

        if draw_titan_sprite(self, screen, font):
            return
        # Mau co the
        body_color = (125, 105, 80)
        armor_color = (95, 95, 80)
        energy_color = (255, 100, 40)

        if self.enraged:
            body_color = (200, 55, 35)
            energy_color = (255, 35, 20)

        if self.hit_timer > 0:
            body_color = (255, 210, 160)

        # Bong Boss
        pygame.draw.ellipse(
            screen,
            (20, 25, 20),
            (x - 70, y + 42, 140, 28)
        )

        # Vong nang luong
        pulse = 65 + (
            pygame.time.get_ticks() % 800
        ) // 80

        pygame.draw.circle(
            screen,
            energy_color,
            (x, y),
            pulse,
            2
        )

        # Hai chan
        for side in (-1, 1):

            leg_x = x + side * 25 - 15

            pygame.draw.rect(
                screen,
                (55, 60, 50),
                (leg_x, y + 25, 30, 38),
                border_radius=6
            )

            pygame.draw.rect(
                screen,
                armor_color,
                (leg_x + 3, y + 30, 24, 17),
                border_radius=4
            )

        # Hai canh tay
        for side in (-1, 1):

            shoulder = (
                x + side * 35,
                y - 20
            )

            elbow = (
                x + side * 60,
                y + 10
            )

            fist = (
                x + side * 65,
                y + 30
            )

            pygame.draw.line(
                screen,
                body_color,
                shoulder,
                elbow,
                28
            )

            pygame.draw.line(
                screen,
                armor_color,
                elbow,
                fist,
                30
            )

            pygame.draw.circle(
                screen,
                (40, 45, 35),
                fist,
                21
            )

            pygame.draw.circle(
                screen,
                body_color,
                fist,
                18
            )

            # Nang luong tren tay
            pygame.draw.circle(
                screen,
                energy_color,
                elbow,
                7
            )

        # Than Boss
        pygame.draw.ellipse(
            screen,
            body_color,
            (x - 45, y - 40, 90, 90)
        )

        pygame.draw.ellipse(
            screen,
            (40, 45, 35),
            (x - 45, y - 40, 90, 90),
            4
        )

        # Giap nguc
        pygame.draw.polygon(
            screen,
            armor_color,
            [
                (x - 37, y - 20),
                (x, y - 35),
                (x + 37, y - 20),
                (x + 28, y + 15),
                (x - 28, y + 15)
            ]
        )

        # Gai tren vai
        for side in (-1, 1):

            pygame.draw.polygon(
                screen,
                (170, 175, 155),
                [
                    (x + side * 30, y - 25),
                    (x + side * 48, y - 65),
                    (x + side * 60, y - 15)
                ]
            )

        # Dau Boss
        pygame.draw.rect(
            screen,
            armor_color,
            (x - 30, y - 85, 60, 52),
            border_radius=12
        )

        pygame.draw.rect(
            screen,
            (35, 40, 30),
            (x - 30, y - 85, 60, 52),
            3,
            border_radius=12
        )

        # Hai mat phat sang
        pygame.draw.line(
            screen,
            energy_color,
            (x - 20, y - 69),
            (x - 7, y - 63),
            7
        )

        pygame.draw.line(
            screen,
            energy_color,
            (x + 20, y - 69),
            (x + 7, y - 63),
            7
        )

        # Mieng
        pygame.draw.rect(
            screen,
            (25, 30, 25),
            (x - 12, y - 48, 24, 6)
        )

        # Loi nang luong truoc nguc
        pygame.draw.polygon(
            screen,
            (255, 185, 70),
            [
                (x, y - 20),
                (x + 19, y + 7),
                (x, y + 35),
                (x - 19, y + 7)
            ]
        )

        pygame.draw.polygon(
            screen,
            energy_color,
            [
                (x, y - 15),
                (x + 14, y + 7),
                (x, y + 28),
                (x - 14, y + 7)
            ]
        )

        pygame.draw.polygon(
            screen,
            (255, 230, 150),
            [
                (x, y - 5),
                (x + 7, y + 7),
                (x, y + 20),
                (x - 7, y + 7)
            ]
        )

        # Thanh mau Boss
        bar_width = 150
        bar_height = 12

        ratio = max(
            0.0,
            min(1.0, self.hp / self.max_hp)
        )

        pygame.draw.rect(
            screen,
            (45, 30, 30),
            (x - 75, y - 110,
             bar_width, bar_height)
        )

        pygame.draw.rect(
            screen,
            (225, 45, 35),
            (x - 75, y - 110,
             int(bar_width * ratio), bar_height)
        )

        pygame.draw.rect(
            screen,
            (220, 195, 115),
            (x - 75, y - 110,
             bar_width, bar_height),
            2
        )

        # Ten Boss va chi so mau
        boss_name = (
            f"{self.name} "
            f"[{int(self.hp)}/{self.max_hp}]"
        )

        name_surface = font.render(
            boss_name,
            True,
            (255, 215, 100)
        )

        screen.blit(
            name_surface,
            name_surface.get_rect(
                center=(x, y - 128)
            )
        )

        # Hien thi trang thai cuong no
        if self.enraged:

            rage_text = font.render(
                "CUỒNG NỘ!",
                True,
                (255, 60, 40)
            )

            screen.blit(
                rage_text,
                rage_text.get_rect(
                    center=(x, y + 85)
                )
            )
    def draw(self, screen, font):

        if self.enemy_type == "crab" and draw_crab(self, screen, font):
            return

        if self.enemy_type == "titan":
            if not self.alive:
                draw_titan_sprite(self, screen, font)
                return
            self.draw_titan(screen, font)
            return

        if self.enemy_type == "mutant":
            if not self.alive:
                draw_mutant_sprite(self, screen, font)
                return
            self.draw_mutant(screen, font)
            return
        if self.enemy_type == "wolf":
            if draw_wolf_boss(self, screen, font):
                return
            self.draw_wolf(screen, font)
            return
        if not self.alive:
            return

        x = int(self.position.x)
        y = int(self.position.y)

        # Bóng quái vật
        pygame.draw.ellipse(
            screen,
            (75, 61, 43),
            (x - 32, y + 10, 64, 20)
        )

        # Vẽ chân cua
        for side in (-1, 1):

            for offset in (-10, 0, 10):

                pygame.draw.lines(
                    screen,
                    (95, 45, 35),
                    False,
                    [
                        (
                            x + side * 12,
                            y + offset
                        ),
                        (
                            x + side * 28,
                            y + offset + 6
                        ),
                        (
                            x + side * 34,
                            y + offset + 16
                        )
                    ],
                    5
                )

            # Vẽ càng cua
            pygame.draw.line(
                screen,
                (120, 50, 40),
                (x + side * 15, y - 8),
                (x + side * 32, y - 22),
                7
            )

            pygame.draw.circle(
                screen,
                (175, 65, 45),
                (x + side * 32, y - 22),
                11
            )

        # Đổi màu khi nhận sát thương
        if self.hit_timer > 0:

            body_color = (255, 180, 140)

        else:

            body_color = (155, 55, 40)

        # Thân cua
        pygame.draw.ellipse(
            screen,
            body_color,
            (x - 24, y - 18, 48, 36)
        )

        # Viền thân
        pygame.draw.ellipse(
            screen,
            (75, 30, 25),
            (x - 24, y - 18, 48, 36),
            2
        )

        # Mắt quái vật
        for eye_x in (-9, 9):

            pygame.draw.circle(
                screen,
                (255, 220, 70),
                (x + eye_x, y - 8),
                4
            )

        # Thanh máu
        bar_width = 65

        ratio = self.hp / self.max_hp

        pygame.draw.rect(
            screen,
            (45, 30, 30),
            (x - 32, y - 48, bar_width, 7)
        )

        pygame.draw.rect(
            screen,
            (220, 40, 40),
            (
                x - 32,
                y - 48,
                int(bar_width * ratio),
                7
            )
        )

        # Hiển thị tên quái vật
        name_surface = font.render(
            self.name,
            True,
            (255, 255, 255)
        )

        name_rect = name_surface.get_rect(
            center=(x, y - 64)
        )

        screen.blit(
            name_surface,
            name_rect
        )
