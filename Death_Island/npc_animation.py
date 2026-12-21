"""Day 17.10: visual-only NPC animation. No gameplay or inventory changes."""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent / 'assets' / 'characters' / 'npcs'
ROLES = {1:'mason', 2:'elena', 3:'victor', 4:'reed'}
DIRECTIONS = ('down','left','right','up')
STATES = ('idle','talk','reward')
CELL = 96
DRAW_SIZE = 80
COUNT = 6
REWARD_DURATION = 0.9
FPS = {'idle':5, 'talk':9, 'reward':COUNT/REWARD_DURATION}
_CACHE = {}

def direction_for(dx,dy,previous='down'):
    if dx*dx+dy*dy < 1:
        return previous
    if abs(dx)>abs(dy):
        return 'right' if dx>0 else 'left'
    return 'down' if dy>0 else 'up'

def load_frames(role):
    if role in _CACHE:
        return _CACHE[role]
    import pygame
    if pygame.display.get_surface() is None:
        raise RuntimeError('Display required before loading NPC sprites')
    clips = {}
    for state in STATES:
        sheet = pygame.image.load(str(ROOT/role/'animations'/f'{state}.png')).convert_alpha()
        if sheet.get_size() != (CELL*COUNT,CELL*len(DIRECTIONS)):
            raise ValueError(f'Invalid NPC sprite sheet: {role}/{state}')
        for row,direction in enumerate(DIRECTIONS):
            clips[state,direction] = tuple(pygame.transform.smoothscale(sheet.subsurface((i*CELL,row*CELL,CELL,CELL)),(DRAW_SIZE,DRAW_SIZE)) for i in range(COUNT))
    _CACHE[role] = clips
    return clips

class NPCVisual:
    def __init__(self, level):
        self.role = ROLES[level]
        self.direction = 'down'
        self.state = 'idle'
        self.elapsed = 0.0
        self.reward_remaining = 0.0
        self.failed = False

    def face(self,dx,dy,near=True):
        if near:
            self.direction = direction_for(dx,dy,self.direction)

    def reward(self):
        self.reward_remaining = REWARD_DURATION
        self.state = 'reward'
        self.elapsed = 0.0

    def update(self,dt,talking=False):
        dt = max(0.0,dt)
        if not math.isfinite(dt):
            return
        if self.reward_remaining>0:
            self.reward_remaining = max(0.0,self.reward_remaining-dt)
        target = 'reward' if self.reward_remaining>0 else 'talk' if talking else 'idle'
        if target != self.state:
            self.state = target
            self.elapsed = 0.0
        else:
            self.elapsed += dt
            if target != 'reward':
                self.elapsed %= COUNT/FPS[target]

    @property
    def frame(self):
        i=int(self.elapsed*FPS[self.state])
        return min(COUNT-1,i) if self.state=='reward' else i%COUNT

    def draw(self,screen,x,y):
        if self.failed:
            return False
        import pygame
        try:
            image = load_frames(self.role)[self.state,self.direction][self.frame]
        except (OSError,ValueError,RuntimeError,pygame.error) as exc:
            self.failed=True
            print(f'NPC sprite fallback ({self.role}): {exc}')
            return False
        # Original feet y+26; transparent cell's feet around row 82.
        rect = image.get_rect(midbottom=(int(x),int(y)+38))
        screen.blit(image,rect)
        return True
