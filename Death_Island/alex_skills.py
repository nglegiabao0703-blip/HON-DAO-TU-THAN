"""Day 16.8: visual-only skill sequences using the intact Combat V2 poses."""
from animation import AnimationClip, DIRECTIONS
from alex_combat_v2 import AlexCombat as CombatV2, load_combat_clips as load_v2
from alex_combat import unit

# Each sequence specifies existing V2 frame indices. No stretching, no loose sword.
# Separate armed/unarmed indices because the V2 sheets have different lengths.
# name: (state, fps, unarmed timeline, armed timeline)
SKILLS = {
    'ENERGY SHIELD': ('cast_shield', 24, (0,1,3,5,7,8,8,8,8,8,8,9,11,13,14,15), (0,1,2,3,4,4,4,4,4,4,4,5,6,11,13,14)),
    'SHOCKWAVE': ('cast_shockwave', 30, (0,2,4,6,8,9,10,11,12,13,14,15), (0,1,3,5,7,8,9,10,11,12,13,14)),
    'TIME SLOW': ('cast_slow', 24, (0,1,2,3,4,5,6,7,7,7,7,7,7,7,7,8,10,12,14,15), (0,1,2,3,3,3,3,3,3,3,3,3,3,3,3,4,6,11,13,14)),
    'ULTIMATE': ('cast_ultimate', 24, (0,1,2,3,3,3,3,3,3,3,4,5,6,7,8,9,10,10,11,12,13,14,15,15), (0,1,2,3,3,3,3,3,3,3,4,5,6,7,8,9,9,10,11,12,13,14,14,14)),
}
STATES = {v[0] for v in SKILLS.values()}


def load_skill_clips(animator):
    """Reuse cached frame surfaces; no disk reads or scaling in the game loop."""
    for state, fps, normal, armed in SKILLS.values():
        for name, source, indices in ((state, 'attack', normal), ('armed_'+state, 'armed_sword_attack', armed)):
            base = animator.clips[source]
            frames = {d: [base.frames[d][i] for i in indices] for d in DIRECTIONS}
            animator.clips[name] = AnimationClip(frames, fps, False, len(indices))


def load_combat_clips(animator):
    load_v2(animator)
    load_skill_clips(animator)


class AlexCombat(CombatV2):
    def start_skill(self, animator, action, direction):
        spec = SKILLS.get(action)
        if animator is None or spec is None or spec[0] not in animator.clips:
            return False
        self.state = spec[0]
        self.direction = unit(direction)
        animator.set_facing(self.direction)
        animator.play(self.state, restart=True)
        return True

    def update(self, animator, motion, dt, moving, dashing, facing, dash_facing):
        # Dash interrupts only the cast animation, never the actual skill or VFX.
        if dashing and self.state in STATES:
            self.state = None
        # Inherited attack start() can interrupt casts; no input is blocked.
        super().update(animator, motion, dt, moving, dashing, facing, dash_facing)


def activate_with_animation(skills, action, player, enemy):
    """Call existing gameplay once, animate only an accepted activation."""
    result = skills.activate(action, player, enemy)
    if result and player.hp > 0:
        animator = getattr(player, 'alex_animator', None)
        combat = getattr(player, 'alex_combat', None)
        if animator is not None and combat is not None:
            combat.start_skill(animator, action, player.facing)
    return result
