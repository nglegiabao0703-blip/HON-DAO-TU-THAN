"""Day 16.9. Render-only reaction layer on top of the verified V3."""
import math
import pygame
from alex_polish_v3 import AlexCombat as CombatV3, load_combat_clips
from alex_reaction_state import ReactionState

class AlexCombat(CombatV3):
    def __init__(self):
        super().__init__()
        self.reaction = ReactionState()

    def observe_player(self, player):
        self.reaction.observe(player.hp, player.level, player.heal_timer)

    def advance_reaction(self, dt):
        self.reaction.advance(dt)

    def draw_character(self, screen, animator, center, sword):
        r = self.reaction
        if r.kind is None or animator.state is None:
            return super().draw_character(screen, animator, center, sword)
        name = 'armed_' + animator.state if sword and self.has_armed_frame(animator) else animator.state
        frame = animator.clips[name].frames[animator.direction][animator.frame_index]
        p = r.progress
        w = animator.draw_size[0]
        origin = pygame.Vector2(center)
        if r.kind == 'hurt':
            # One rigid transform of the whole sprite including the sword.
            # Recoil is a visual displacement, not physics or collision movement.
            strength = math.sin(math.pi * min(1., p*2.0)) if p < .5 else .22*math.sin(2*math.pi*(p-.5))
            vectors = {'right': (1,0), 'left': (-1,0), 'down': (0,1), 'up': (0,-1)}
            direction = pygame.Vector2(vectors[animator.direction])
            sign = -1 if animator.direction == 'left' else 1
            angle = sign * 13 * strength
            tinted = frame.copy()
            # Tint without modifying the cached original frame.
            flash = max(0., 1.-p*3.)
            toned = int(255-115*flash)
            tinted.fill((255, toned, toned, 255), special_flags=pygame.BLEND_RGBA_MULT)
            rotated = pygame.transform.rotozoom(tinted, angle, 1.)
            # Rotate around a point near the feet rather than around the chest.
            pivot = pygame.Vector2(0, w*.27)
            origin += pivot - pivot.rotate(-angle) - direction * (w*.075*strength)
            return screen.blit(rotated, rotated.get_rect(center=(round(origin.x),round(origin.y))))
        # Healing does not replace attack/cast/dash/walk/run. For idle only,
        # reuse intact V3 charge poses (including matching baked sword poses).
        if animator.state == 'idle':
            heal_name = 'armed_cast_slow' if sword else 'cast_slow'
            clip = animator.clips.get(heal_name)
            if clip is not None:
                pose = min(1., p/.28, (1.-p)/.30)
                index = min(clip.count-1, round(max(0.,pose)*min(10,clip.count-1)))
                frame = clip.frames[animator.direction][index]
            origin.y -= math.sin(math.pi*p)*w*.035
        # Soft green aura below the sprite. Existing healing text/rings remain.
        size = max(12, round(w*.58))
        aura = pygame.Surface((size,size), pygame.SRCALPHA)
        alpha = round(75*math.sin(math.pi*p))
        for n in range(3):
            pygame.draw.ellipse(aura, (75,235,135,max(0,alpha-n*16)), (n*3, size//2+n*2, size-n*6, max(2,size//3-n*4)), 1 if n else 0)
        screen.blit(aura, aura.get_rect(center=(round(origin.x),round(origin.y+w*.16))))
        return screen.blit(frame, frame.get_rect(center=(round(origin.x),round(origin.y))))
