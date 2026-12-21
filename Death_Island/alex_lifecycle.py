"""Day 16.10. Rendering only, extends the reactions package."""
import math
import pygame
from alex_reactions import AlexCombat as ReactionCombat, load_combat_clips
from alex_lifecycle_state import LifecycleState


def seconds():
    return pygame.time.get_ticks()/1000.0


def ease(p):
    p = max(0., min(1., p))
    return p*p*(3.-2.*p)


class AlexCombat(ReactionCombat):
    def __init__(self):
        super().__init__()
        self.lifecycle = LifecycleState()
        self.death_drawn = False
        self.death_pose = None

    def observe_player(self, player):
        super().observe_player(player)
        self.lifecycle.observe(player.hp, player.level, seconds())
        if self.lifecycle.death_at is None:
            self.death_pose = None

    def pose(self, animator, sword, state, index=0, direction=None):
        name = ('armed_'+state) if sword and 'armed_'+state in animator.clips else state
        clip = animator.clips.get(name)
        if clip is None:
            return None
        return clip.frames[direction or animator.direction][min(clip.count-1,max(0,index))]

    def glow(self, screen, center, w, p, victory=False):
        p = max(0., min(1.,p))
        size = max(64, round(w*1.8))
        layer = pygame.Surface((size,size),pygame.SRCALPHA)
        cx = cy = size//2
        alpha = round(190*math.sin(math.pi*p))
        for j in range(3):
            r = round(w*(.22+.34*p)+j*6)
            pygame.draw.ellipse(layer,(255,204+j*12,75,max(0,alpha-j*35)),(cx-r,cy+round(w*.22)-r//3,2*r,max(2,2*r//3)),2)
        for j in range(12):
            theta = j*math.tau/12+p*1.3
            x = cx+round(math.cos(theta)*w*(.22+.25*p))
            y = cy+round(math.sin(theta)*w*.13-w*.55*p)
            pygame.draw.circle(layer,(255,230,135,alpha), (x,y),2+(j%2))
        screen.blit(layer,layer.get_rect(center=center))

    def draw_death(self, screen, animator, center, sword, now):
        if self.death_pose is None:
            self.death_pose = (self.pose(animator,sword,'idle'), animator.direction)
        base, direction = self.death_pose
        if base is None:
            return None
        age = self.lifecycle.age(self.lifecycle.death_at,now) or 0.
        # Brief recoil followed by a rigid fall about the feet; no physics edits.
        sign = -1 if direction=='left' else 1
        if age < .12:
            angle = -sign*10*math.sin(math.pi*age/.12)
        else:
            angle = sign*87*ease((age-.12)/.55)
        pivot = pygame.Vector2(0, animator.draw_size[1]*.27)
        origin = pygame.Vector2(center)+pivot-pivot.rotate(-angle)
        rotated = pygame.transform.rotozoom(base,angle,1.)
        if age < .15:
            rotated.fill((255,160,160,255),special_flags=pygame.BLEND_RGBA_MULT)
        return screen.blit(rotated,rotated.get_rect(center=(round(origin.x),round(origin.y))))

    def draw_character(self, screen, animator, center, sword):
        now = seconds()
        if self.lifecycle.death_at is not None:
            result = self.draw_death(screen,animator,center,sword,now)
            self.death_drawn = result is not None
            if result is not None:return result
        age = self.lifecycle.age(self.lifecycle.level_at,now)
        if age is None or age >= 1.55:
            return super().draw_character(screen,animator,center,sword)
        p = age/1.55
        self.glow(screen,center,animator.draw_size[0],p)
        # Only replace idle, never interrupt a live attack, dash or cast.
        if animator.state == 'idle' and self.reaction.kind is None:
            name = 'armed_cast_slow' if sword else 'cast_slow'
            clip = animator.clips.get(name)
            if clip is not None:
                q = max(0.,min(1.,age/.38,(1.55-age)/.48))
                frame = self.pose(animator,sword,'cast_slow',round(ease(q)*min(12,clip.count-1)))
                return screen.blit(frame,frame.get_rect(center=(round(center[0]),round(center[1]-4*math.sin(math.pi*p)))))
        return super().draw_character(screen,animator,center,sword)

    def draw_victory_pose(self, screen, animator, center, sword, now):
        age = self.lifecycle.age(self.lifecycle.victory_at,now)
        if age is None:return
        clip = animator.clips.get('armed_cast_ultimate' if sword else 'cast_ultimate')
        # Play a one-shot full-body salute/energy release, then settle to idle.
        if age < 1.35 and clip:
            frame = self.pose(animator,sword,'cast_ultimate',int(age/1.35*clip.count),'down')
        else:
            frame = self.pose(animator,sword,'idle',int(age*6)%6,'down')
        if frame is None:return
        if age < 2.2:self.glow(screen,center,animator.draw_size[0],age/2.2,True)
        screen.blit(frame,frame.get_rect(center=center))


def draw_lifecycle_overlay(screen, player, game_state, level_manager):
    """Called after drawing, before display.flip. No game-state changes."""
    c = getattr(player,'alex_combat',None)
    a = getattr(player,'alex_animator',None)
    if not isinstance(c,AlexCombat):return
    try:
        if game_state != 'playing' or a is None:
            c.lifecycle.victory(False,seconds());return
        c.observe_player(player)
        now = seconds()
        victory = player.hp > 0 and 4 in level_manager.completed_levels
        c.lifecycle.victory(victory,now)
        armed = player.equipped_weapon == 'IRON SWORD'
        if victory or (player.hp <= 0 and not c.death_drawn):
            # A small character vignette for screens that skip Player.draw().
            # Keep the center of the original end screen free for its text.
            tile = pygame.Surface((176,176),pygame.SRCALPHA)
            if victory:c.draw_victory_pose(tile,a,(88,78),armed,now)
            else:c.draw_death(tile,a,(88,78),armed,now)
            screen.blit(tile,(max(0,screen.get_width()-190),max(0,screen.get_height()-205)))
    finally:
        c.death_drawn = False
