"""Visual attacks only. Existing enemy.try_attack remains the authority."""
import math
from combat_anchors import ANCHORS

DIRECTIONS = ('down', 'left', 'right', 'up')
CLIPS = (('attack', 8, 32), ('sword_attack', 10, 40))


def load_combat_clips(animator):
    for name, count, fps in CLIPS:
        animator.load_sheet(name, name + '.png', count, fps, loop=False)


def unit(vector, fallback=(0., 1.)):
    x, y = vector
    length = math.hypot(x, y)
    return (x/length, y/length) if length > 1e-8 else fallback


class AlexCombat:
    def __init__(self):
        self.state = None
        self.direction = (0., 1.)

    def start(self, animator, sword, direction):
        state = 'sword_attack' if sword else 'attack'
        if animator is None or state not in animator.clips:
            return
        self.state = state
        self.direction = unit(direction)
        animator.set_facing(self.direction)
        animator.play(state, restart=True)

    def update(self, animator, motion, dt, moving, dashing, facing, dash_facing):
        # Update locomotion state even while a visual attack plays.
        state = motion.choose(dt, moving, dashing)
        if self.state and animator.state == self.state and not animator.finished:
            animator.set_facing(self.direction)
        else:
            self.state = None
            animator.set_facing(dash_facing if dashing else facing)
            animator.play(state if state in animator.clips else 'idle')
        animator.update(dt)

    def sword_pose(self, animator):
        if self.state != 'sword_attack' or animator is None or animator.state != self.state:
            return None
        # Use the sprite's matching glove position and sweep through the old VFX angle.
        row = DIRECTIONS.index(animator.direction)
        x, y = ANCHORS[self.state][row][animator.frame_index]
        progress = min(1., animator.elapsed / (animator.clips[self.state].count / animator.clips[self.state].fps))
        a = math.radians(-60 + 120 * progress)
        fx, fy = self.direction
        direction = (fx*math.cos(a)-fy*math.sin(a), fx*math.sin(a)+fy*math.cos(a))
        w, h = animator.draw_size
        return direction, ((x-48)*w/96, (y-48)*h/96-8*h/96)


def attack_with_animation(enemy, player):
    """Invoke exactly one original attack, preserve its result and cooldown logic."""
    before_hp = enemy.hp
    before_timer = getattr(enemy, 'last_player_attack', None)
    result = enemy.try_attack(player)
    hit = enemy.hp < before_hp
    accepted = hit or result is True or getattr(enemy, 'last_player_attack', None) != before_timer
    if accepted and player.hp > 0:
        animator = getattr(player, 'alex_animator', None)
        combat = getattr(player, 'alex_combat', None)
        if animator is not None and combat is not None:
            # On a confirmed hit, point at the target; otherwise use existing facing.
            direction = enemy.position - player.position if hit else player.facing
            combat.start(animator, player.equipped_weapon == 'IRON SWORD', unit(direction, unit(player.facing)))
    return result
