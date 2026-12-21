"""Day17.6: visual-only wolf boss. No gameplay writes or asset IO until first draw."""
from pathlib import Path
import time
import pygame

ASSET_DIR = Path(__file__).resolve().parent / 'assets' / 'characters' / 'wolf_boss' / 'animations'
DIRECTIONS = ('down', 'left', 'right', 'up')
CLIPS = ('idle', 'walk', 'attack', 'hurt', 'death')
SIZE = 112
_cache = None
_failed = False

class WolfVisual:
    def __init__(self):
        self.facing = 'down'
        self.phase = 0.0
        self.moving = False
        self.windup = 0.0
        self.recovery = 0.0
        self.attack_facing = 'down'
        self.hurt = 0.0
        self.dead_at = None

    def step(self, dt, dx, dy, moved, before, after, near):
        dt = max(0.0, dt)
        self.phase += dt
        self.moving = moved > 0.05
        self.recovery = max(0.0, self.recovery - dt)
        self.hurt = max(0.0, self.hurt - dt)
        if abs(dx) + abs(dy) > .001 and not self.recovery:
            self.facing = ('right' if dx > 0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up')
        self.windup = 0.0
        if after > before + .00001:  # real contact attack (including shield block)
            self.attack_facing = self.facing
            self.recovery = .30
        elif near and 0 < after <= .24 and not self.recovery:
            self.windup = .24 - after + .00001

    def damaged(self, alive):
        if alive:
            self.hurt = .20
        elif self.dead_at is None:
            self.dead_at = time.monotonic()

    def frame(self, now=None):
        if self.dead_at is not None:
            elapsed = (time.monotonic() if now is None else now) - self.dead_at
            if elapsed >= .65:
                return None
            return 'death', self.facing, min(5, max(0, int(elapsed/.65*6)))
        if self.hurt > 0:
            return 'hurt', self.facing, min(5, max(0,int((.20-self.hurt)*30)))
        if self.recovery > 0:
            return 'attack', self.attack_facing, min(5,3+int((.30-self.recovery)*10))
        if self.windup > 0:
            return 'attack', self.facing, min(2,int(self.windup*12))
        return ('walk' if self.moving else 'idle'), self.facing, int(self.phase*(13 if self.moving else 6))%6


def load_frames():
    global _cache, _failed
    if _cache is not None or _failed:
        return _cache
    try:
        result = {}
        for clip in CLIPS:
            sheet = pygame.image.load(str(ASSET_DIR/(clip+'.png'))).convert_alpha()
            if sheet.get_size() != (768,512):
                raise ValueError('Bad wolf sheet dimensions: '+clip)
            for row,d in enumerate(DIRECTIONS):
                for col in range(6):
                    tile = sheet.subsurface((col*128,row*128,128,128))
                    result[clip,d,col] = pygame.transform.smoothscale(tile,(SIZE,SIZE))
        _cache = result
    except (OSError, ValueError, pygame.error) as exc:
        _failed = True
        print('WOLF ART FALLBACK:',exc)
    return _cache


def draw_wolf_boss(enemy, screen, font):
    """True means handled; False preserves legacy live wolf renderer."""
    visual = enemy._wolf_visual
    key = visual.frame()
    if key is None:
        return True
    frames = load_frames()
    if frames is None:
        return False
    x,y = int(enemy.position.x),int(enemy.position.y)
    image = frames[key]
    if not enemy.alive:
        screen.blit(image,image.get_rect(center=(x,y)))
        return True
    pygame.draw.ellipse(screen,(65,55,40),(x-36,y+30,72,13))
    screen.blit(image,image.get_rect(center=(x,y)))
    w=92; ratio=max(0,min(1,enemy.hp/enemy.max_hp))
    pygame.draw.rect(screen,(34,28,25),(x-w//2,y-58,w,7),border_radius=3)
    pygame.draw.rect(screen,(205,55,39),(x-w//2,y-58,int(w*ratio),7),border_radius=3)
    pygame.draw.rect(screen,(142,116,74),(x-w//2,y-58,w,7),1,border_radius=3)
    label=font.render(enemy.name,True,(208,244,177))
    screen.blit(label,label.get_rect(center=(x,y-70)))
    return True
