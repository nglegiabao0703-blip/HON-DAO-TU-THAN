"""Day 17: game-side waves. Existing Enemy remains the boss and melee authority."""
import pygame
from enemy import Enemy
from encounter_waves import EncounterWaves
from alex_combat import attack_with_animation
from minion_animation import MinionVisual, draw_minion_sprite

NAMES = {1: 'Cua biến dị nhỏ', 2: 'Sói nhiễm độc', 3: 'Thí nghiệm lỗi', 4: 'Lính biến dị'}
COLORS = {1: (160, 76, 48), 2: (94, 111, 70), 3: (114, 132, 85), 4: (90, 108, 126)}

class Minion(Enemy):
    def __init__(self, position, ticket):
        super().__init__(*position)
        self.ticket = ticket
        # Do not inherit the special attacks or rage of a boss.
        self.enemy_type = 'minion'
        self.name = NAMES[ticket.level]
        self.hp = self.max_hp = ticket.hp
        self.damage, self.speed, self.exp_reward = ticket.damage, ticket.speed, ticket.exp
        self.radius = (17, 20, 22, 24)[ticket.level - 1]
        self.attack_timer = 0.45
        self._minion_visual = MinionVisual()

    def update(self, dt, player, speed_multiplier=1.0, shield_active=False):
        before, timer = self.position.copy(), self.attack_timer
        result = super().update(dt, player, speed_multiplier, shield_active)
        if self.alive and player.hp > 0:
            self._minion_visual.step(dt, player.position-self.position, self.position.distance_to(before), timer, self.attack_timer)
        return result

    def take_damage(self, damage):
        if self.alive:
            self.hp = max(0, self.hp - damage)
            self.hit_timer = 0.2
            self.alive = self.hp > 0
            self._minion_visual.damaged(self.alive)

    def draw(self, screen, font):
        if draw_minion_sprite(self, screen, font):
            return
        if not self.alive:
            return
        x, y = map(int, self.position)
        r = self.radius
        color = (242, 155, 122) if self.hit_timer > 0 else COLORS[self.ticket.level]
        outline = (37, 43, 38)
        pygame.draw.ellipse(screen, (45, 45, 37), (x-r-4, y+r//2, 2*r+8, 12))
        if self.ticket.level == 1:
            for side in (-1, 1):
                for dy in (-6, 0, 6):
                    pygame.draw.lines(screen, outline, False, [(x+side*8,y+dy),(x+side*r,y+dy+4),(x+side*(r+6),y+dy+11)], 3)
                pygame.draw.circle(screen, color, (x+side*r,y-10), 7)
            pygame.draw.ellipse(screen, color, (x-r,y-r//2,2*r,r+7))
        elif self.ticket.level == 2:
            pygame.draw.ellipse(screen, color, (x-r,y-r//2,2*r, r+9))
            for side in (-1,1):
                pygame.draw.line(screen, outline, (x+side*10,y+4),(x+side*13,y+16),5)
                pygame.draw.polygon(screen, color, [(x+side*9,y-9),(x+side*13,y-23),(x+side*2,y-13)])
            pygame.draw.circle(screen, color, (x,y-9), 11)
        else:
            for side in (-1,1):
                pygame.draw.line(screen, outline,(x+side*8,y+4),(x+side*10,y+r),8)
                pygame.draw.line(screen,color,(x+side*10,y-12),(x+side*(r-2),y+5),9)
            pygame.draw.rect(screen,color,(x-14,y-18,28,32),border_radius=5)
            pygame.draw.circle(screen, (110,122,107) if self.ticket.level==3 else outline,(x,y-21),11)
            if self.ticket.level==4:
                pygame.draw.rect(screen,outline,(x-10,y-12,20,16),border_radius=3)
        for side in (-1,1):
            pygame.draw.circle(screen,(255,210,95),(x+side*5,y-8 if self.ticket.level<=2 else y-22),2)
        width=2*r+8
        pygame.draw.rect(screen,outline,(x-width//2,y-r-25,width,5))
        pygame.draw.rect(screen,(204,72,55),(x-width//2,y-r-25,int(width*self.hp/self.max_hp),5))


class WaveEncounter:
    def __init__(self, level, boss, player, bounds):
        self.core = EncounterWaves(level)
        self.boss = boss  # alive but inaccessible until boss_spawned; LevelManager uses this object
        self.minions = []
        self._minion_corpses = []
        self.bounds = bounds
        self.wait = 0.0
        self.last_attack = float('-inf')
        self._spawn_wave(player)

    def _spawn_wave(self, player):
        # Choose spaced points inside arena, away from Alex and the NPC on the left.
        b = self.bounds
        candidates = [pygame.Vector2(b.left+b.width*x, b.top+b.height*y)
                      for x in (.48,.70,.88) for y in (.22,.52,.80)]
        selected = []
        for ticket in self.core.start_next_wave():
            pos = max(candidates, key=lambda p: min([p.distance_to(player.position)] + [p.distance_to(q) for q in selected]))
            candidates.remove(pos)
            selected.append(pos)
            self.minions.append(Minion(pos,ticket))

    def targets(self):
        if self.core.boss_spawned:
            return (self.boss,) if self.boss.alive else ()
        return tuple(m for m in self.minions if m.alive)

    def choose_target(self, player):
        targets = self.targets()
        if not targets:
            return None
        def score(e):
            delta = e.position - player.position
            d = delta.length()
            # In-range targets first. Prefer facing, but do not reduce old melee range.
            front = delta.dot(player.facing)/d if d else 1.0
            return (d > 100, d + 24*(1-front))
        return min(targets,key=score)

    def attack(self, player):
        if player.hp <= 0:
            return None
        target = self.choose_target(player)
        if target is None:
            return None
        # Enemy.try_attack owns the real 0.5 second cooldown; share it across targets.
        target.last_player_attack = self.last_attack
        hp = target.hp
        attack_with_animation(target,player)
        self.last_attack = target.last_player_attack
        return target if target.hp < hp else None

    def collect_rewards(self, player):
        """Return (EXP total, boss killed now), grant rewards exactly once."""
        exp = 0
        self._minion_corpses[:] = [m for m in self._minion_corpses if not m._minion_visual.death_finished()]
        for m in self.minions[:]:
            if not m.alive:
                award = self.core.defeated(m.ticket.token)
                if award:
                    player.gain_exp(award)
                    exp += award
                self.minions.remove(m)
                self._minion_corpses.append(m)
        boss_killed = False
        if self.core.boss_spawned and not self.boss.alive and self.core.mark_boss_defeated():
            if not self.boss.exp_given:
                self.boss.exp_given = True
                player.gain_exp(self.boss.exp_reward)
                exp += self.boss.exp_reward
            boss_killed = True
        return exp, boss_killed

    def advance(self, dt, player):
        if player.hp <= 0:
            return False
        if self.core.phase not in ('wave_ready','boss_ready'):
            self.wait = 0.0
            return False
        self.wait += dt
        delay = 1.5 if self.core.boss_ready else .8
        if self.wait < delay:
            return False
        self.wait = 0.0
        if self.core.boss_ready:
            if self.boss.position.distance_to(player.position) < 190:
                b = self.bounds
                self.boss.position = max((pygame.Vector2(b.left+b.width*x,b.top+b.height*y) for x in (.30,.82) for y in (.28,.72)),key=lambda p:p.distance_to(player.position))
            return self.core.mark_boss_spawned()
        self._spawn_wave(player)
        return False

    def update_enemies(self, dt, player, speed_multiplier=1.0, shield_active=False):
        targets = self.targets()
        blocked = False
        for e in targets:
            e.update(dt,player,speed_multiplier=speed_multiplier,shield_active=shield_active)
            blocked = blocked or e.shield_blocked
        # Soft separation for minions, not boss dash/orb logic.
        if not self.core.boss_spawned:
            for i,a in enumerate(targets):
                for b in targets[i+1:]:
                    delta = b.position-a.position
                    d = delta.length()
                    overlap = a.radius+b.radius+4-d
                    if overlap > 0:
                        axis = delta/d if d > .001 else pygame.Vector2(1,0)
                        push = axis*min(overlap/2,90*dt)
                        a.position -= push
                        b.position += push
            for e in targets:
                b = self.bounds
                e.position.x = max(b.left+e.radius,min(b.right-e.radius,e.position.x))
                e.position.y = max(b.top+e.radius,min(b.bottom-e.radius,e.position.y))
        return blocked

    def draw(self, screen, font):
        # Corpses are cosmetic only, and are pruned even when combat is paused.
        self._minion_corpses[:] = [m for m in self._minion_corpses if not m._minion_visual.death_finished()]
        if screen is not None:
            for m in self._minion_corpses:
                m.draw(screen,font)
            # Death before the next reward collection must still render.
            for m in self.minions:
                if not m.alive:
                    m.draw(screen,font)
        for e in self.targets():
            e.draw(screen,font)
        # Cosmetic corpse only: never add it back to targets/rewards.
        if self.core.boss_spawned and not self.boss.alive and self.boss.enemy_type in ('crab', 'wolf', 'mutant', 'titan'):
            self.boss.draw(screen,font)

    def victory_animation_done(self):
        # Only final boss gets a short visual delay; reward/mission logic stays unchanged.
        visual = getattr(self.boss, '_titan_visual', None)
        return visual is None or visual.death_finished()

    def mission(self):
        c = self.core
        if c.boss_ready:
            return 'CẢNH BÁO: BOSS SẮP XUẤT HIỆN!'
        if not c.boss_spawned:
            return f'Đợt {c.wave_index}/{len(c.spec.waves)} | Quái phụ: {c.kills}/{c.total}'
        if not c.boss_defeated:
            return f'BOSS: {self.boss.name} | Quái phụ: {c.kills}/{c.total}'
        return None
