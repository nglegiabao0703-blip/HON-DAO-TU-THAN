"""Full-body visual-only animation upgrade for Death Island Day 16.
Existing combat/skill hooks, hit detection and effects stay authoritative.
"""
from animation import AlexAnimator
from alex_combat_v2 import load_combat_clips as load_v2
from alex_skills import AlexCombat as SkillCombat, SKILLS

SPECS = {
    'attack': (18, 45), 'sword_attack': (20, 50),
    'cast_shield': (24, 36), 'cast_shockwave': (18, 45),
    'cast_slow': (30, 36), 'cast_ultimate': (36, 36),
}
SHEETS = dict(SPECS)
SHEETS.update({'armed_' + name: spec for name, spec in SPECS.items() if name != 'attack'})


def load_combat_clips(animator):
    # Keep the already verified movement and equipped idle frames from V2.
    # Day16.12: V3 replaces V2 attacks; load only the retained movement variants.
    for state in ('idle', 'walk', 'run', 'dash'):
        clip = animator.clips[state]
        animator.load_sheet('armed_' + state, 'v2_armed_' + state + '.png',
                            clip.count, clip.fps, loop=clip.loop)
    # Wider transparent cells prevent blade clipping, not smaller characters.
    w, h = animator.draw_size
    wide = AlexAnimator(draw_size=(round(w * 144 / 96), round(h * 144 / 96)))
    for name, (count, fps) in SHEETS.items():
        wide.load_sheet(name, 'v3_' + name + '.png', count, fps,
                        frame_size=(144, 144), loop=False)
    # Commit only after all new assets load successfully.
    animator.clips.update(wide.clips)


class AlexCombat(SkillCombat):
    """Retain inherited state transitions; new clips contain easing baked into frames."""
    pass
