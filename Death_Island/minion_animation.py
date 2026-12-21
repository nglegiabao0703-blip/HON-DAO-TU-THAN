"""Cosmetic-only minion animation. Enemy retains all combat authority."""
from pathlib import Path
import time
import pygame

ROOT = Path(__file__).resolve().parent / 'assets/characters/minions'
KINDS = {1:'crab', 2:'wolf', 3:'mutant', 4:'soldier'}
SIZES = {1:64, 2:80, 3:88, 4:96}
DIRECTIONS = ('down','left','right','up')
CLIPS = ('idle','walk','attack','hurt','death')
DEATH_DURATION = .65
FPS = {'idle':6,'walk':11,'attack':16,'hurt':24,'death':6/DEATH_DURATION}
_cache = {}
_failed = set()

def frame_index(progress):
    return max(0,min(5,int(progress*6)))

class MinionVisual:
    def __init__(self):
        self.facing = 'down'
        self.phase = 0.0
        self.moving = False
        self.attack = self.hurt = 0.0
        self.dead_at = None

    def step(self, dt, delta, distance_moved, attack_before, attack_after):
        dt=max(0.,dt)
        self.phase += dt
        self.moving = distance_moved > .05
        self.attack=max(0.,self.attack-dt)
        self.hurt=max(0.,self.hurt-dt)
        # Existing melee timer is reset to 1.0 when an attack actually occurs,
        # including an attack blocked by the player's shield.
        if attack_after > max(0.,attack_before-dt)+.00001:
            self.attack=.375
        if abs(delta.x)+abs(delta.y) > .001:
            self.facing = ('right' if delta.x>0 else 'left') if abs(delta.x)>abs(delta.y) else ('down' if delta.y>0 else 'up')

    def damaged(self, alive):
        if alive:
            self.hurt=.25
        elif self.dead_at is None:
            self.dead_at=time.monotonic()

    def death_finished(self, now=None):
        return self.dead_at is not None and (time.monotonic() if now is None else now)-self.dead_at>=DEATH_DURATION

    def frame(self, now=None):
        d=self.facing
        if self.dead_at is not None:
            if self.death_finished(now): return None
            elapsed=(time.monotonic() if now is None else now)-self.dead_at
            return 'death',d,frame_index(elapsed/DEATH_DURATION)
        if self.hurt>0: return 'hurt',d,frame_index(1-self.hurt/.25)
        if self.attack>0: return 'attack',d,min(5,1+int((.375-self.attack)*16))
        clip='walk' if self.moving else 'idle'
        return clip,d,int(self.phase*FPS[clip])%6

def load_frames(level):
    if level in _cache: return _cache[level]
    if level in _failed: return None
    # Only the active species is decoded, and all copies share the cached surfaces.
    try:
        size=SIZES[level]; frames={}
        for clip in CLIPS:
            sheet=pygame.image.load(str(ROOT/KINDS[level]/(clip+'.png'))).convert_alpha()
            if sheet.get_size()!=(size*6,size*4): raise ValueError('Bad minion sheet: '+clip)
            for row,d in enumerate(DIRECTIONS):
                for i in range(6): frames[clip,d,i]=sheet.subsurface((i*size,row*size,size,size)).copy()
        _cache[level]=frames
        return frames
    except (OSError,ValueError,pygame.error) as exc:
        _failed.add(level); print('MINION ART FALLBACK:',level,exc); return None

def draw_minion_sprite(e, screen, font):
    key=e._minion_visual.frame()
    if key is None: return True
    frames=load_frames(e.ticket.level)
    if frames is None: return False
    x,y=map(int,e.position); r=e.radius; image=frames[key]
    if e.alive:
        pygame.draw.ellipse(screen,(29,34,29),(x-r-3,y+r//2,2*r+6,11))
    screen.blit(image,image.get_rect(center=(x,y)))
    if e.alive:
        width=2*r+8; top=y-SIZES[e.ticket.level]//2-7
        ratio=max(0.,min(1.,e.hp/e.max_hp))
        pygame.draw.rect(screen,(37,43,38),(x-width//2,top,width,5))
        pygame.draw.rect(screen,(204,72,55),(x-width//2,top,int(width*ratio),5))
        # Small name distinguishes all four species without touching the hitbox.
        label=font.render(e.name,True,(224,229,208))
        screen.blit(label,label.get_rect(center=(x,top-9)))
    return True
