"""TITAN visual state only. The existing Enemy owns damage, timers and collisions."""
from pathlib import Path
import math
import time
import pygame
from day17_balance import SLAM_WARNING, DASH_WARNING, ORB_WARNING

ASSET_DIR = Path(__file__).resolve().parent / 'assets/characters/titan_boss/animations'
DIRECTIONS = ('down','left','right','up')
CLIPS = ('idle','walk','attack','charge','slam','dash_charge','dash','orb_charge','orb_cast','rage','hurt','death')
SIZE = 192
DEATH_DURATION = 1.2
_cache = None
_failed = False


def index(progress):
    return max(0,min(5,int(progress*6)))


class TitanVisual:
    def __init__(self):
        self.facing = 'down'
        self.phase = 0.0
        self.moving = False
        self.attack = self.hurt = self.rage = self.release = self.dash_end = 0.0
        self.warning = self.flash = self.dash_warning = self.orb_warning = 0.0
        self.dashing = False
        self.dead_at = None

    @staticmethod
    def snapshot(e):
        return (e.position.copy(), e.attack_timer, e.enraged, e.orb_warning, e.dash_active)

    def step(self, dt, e, player, previous):
        dt = max(0.,dt)
        pos, attack, was_enraged, orb_before, dash_before = previous
        self.phase += dt
        self.moving = e.position.distance_to(pos) > .05
        for key in ('attack','hurt','rage','release','dash_end'):
            setattr(self,key,max(0.,getattr(self,key)-dt))
        self.warning, self.flash = e.slam_warning, e.slam_flash
        self.dash_warning, self.dashing, self.orb_warning = e.dash_warning, e.dash_active, e.orb_warning
        if orb_before > 0 and e.orb_warning <= 0 and e.orb_position is not None:
            self.release = .45
        if dash_before and not e.dash_active:
            self.dash_end = .16
        if not was_enraged and e.enraged:
            self.rage = .65
        if e.attack_timer > attack+.00001:
            self.attack = .36
        # Lock facing to the already chosen cast/dash direction, never retarget gameplay.
        delta = player.position-e.position
        if self.dash_warning or self.dashing or self.dash_end:
            if e.dash_target is not None:
                delta = e.dash_target-e.position if not self.dash_end else e.position-pos
        elif self.orb_warning or self.release:
            delta = e.orb_direction
        elif self.warning or self.flash:
            if self.warning < SLAM_WARNING or self.flash:
                return
        if abs(delta.x)+abs(delta.y)>.001:
            self.facing = ('right' if delta.x>0 else 'left') if abs(delta.x)>abs(delta.y) else ('down' if delta.y>0 else 'up')

    def damaged(self, alive):
        if alive:
            self.hurt = .20
        elif self.dead_at is None:
            self.dead_at = time.monotonic()

    def death_finished(self, now=None):
        return self.dead_at is not None and (time.monotonic() if now is None else now)-self.dead_at >= DEATH_DURATION

    def frame(self, now=None):
        d = self.facing
        if self.dead_at is not None:
            if self.death_finished(now): return None
            elapsed = (time.monotonic() if now is None else now)-self.dead_at
            return 'death',d,index(elapsed/DEATH_DURATION)
        if self.warning>0: return 'charge',d,index(1-self.warning/SLAM_WARNING)
        if self.flash>0: return 'slam',d,index(1-self.flash/.5)
        if self.dash_warning>0: return 'dash_charge',d,index(1-self.dash_warning/DASH_WARNING)
        if self.dashing: return 'dash',d,int(self.phase*16)%6
        if self.dash_end>0: return 'dash',d,5
        if self.orb_warning>0: return 'orb_charge',d,index(1-self.orb_warning/ORB_WARNING)
        if self.release>0: return 'orb_cast',d,index(1-self.release/.45)
        if self.hurt>0: return 'hurt',d,index(1-self.hurt/.20)
        if self.attack>0: return 'attack',d,min(5,2+int((.36-self.attack)*12))
        if self.rage>0: return 'rage',d,index(1-self.rage/.65)
        return ('walk' if self.moving else 'idle'),d,int(self.phase*(9 if self.moving else 6))%6


def load_frames():
    global _cache,_failed
    if _cache is not None or _failed: return _cache
    try:
        frames={}
        for clip in CLIPS:
            sheet=pygame.image.load(str(ASSET_DIR/(clip+'.png'))).convert_alpha()
            if sheet.get_size()!=(SIZE*6,SIZE*4): raise ValueError('Bad TITAN sheet: '+clip)
            for row,d in enumerate(DIRECTIONS):
                for i in range(6): frames[clip,d,i]=sheet.subsurface((i*SIZE,row*SIZE,SIZE,SIZE)).copy()
        _cache=frames
    except (OSError,ValueError,pygame.error) as exc:
        _failed=True; print('TITAN ART FALLBACK:',exc)
    return _cache


def draw_pose_effect(screen, center, key, size=SIZE):
    """Cosmetic energy accents. Existing ground warnings and actual orb are drawn by Enemy."""
    clip,d,i=key; x,y=center; scale=size/SIZE
    dx,dy={'down':(0,1),'left':(-1,0),'right':(1,0),'up':(0,-1)}[d]
    def point(a,b): return (int(x+a*scale),int(y+b*scale))
    if clip=='orb_charge':
        # Core glow, not a second projectile. Keep it aligned with the torso.
        cx,cy=point(dx*18,-19+dy*9); rad=max(2,int((6+i*2)*scale))
        pygame.draw.circle(screen,(255,135,28),(cx,cy),rad, max(1,int(2*scale)))
        pygame.draw.circle(screen,(255,234,155),(cx,cy),max(2,rad//3))
    elif clip=='dash':
        for k in range(3):
            a=45+k*8; b=(k-1)*13
            pygame.draw.line(screen,(255,106+35*k,43),point(-dx*a-dy*b,-dy*a+dx*b),point(-dx*(a+25)-dy*b,-dy*(a+25)+dx*b),max(1,int(2*scale)))
    elif clip=='rage':
        for k in range(8):
            a=(k*math.pi/4)+i*.3
            pygame.draw.line(screen,(255,95,34),point(48*math.cos(a),48*math.sin(a)),point(57*math.cos(a),57*math.sin(a)),max(1,int(2*scale)))


def draw_titan_sprite(e,screen,font):
    key=e._titan_visual.frame()
    if key is None: return True
    frames=load_frames()
    if frames is None: return False
    x,y=map(int,e.position); image=frames[key]
    if e.alive:
        pygame.draw.ellipse(screen,(20,25,20),(x-64,y+49,128,22))
        if e.enraged:
            pygame.draw.circle(screen,(235,68,38),(x,y),64+int(4*math.sin(e._titan_visual.phase*9)),3)
    screen.blit(image,image.get_rect(center=(x,y)))
    draw_pose_effect(screen,(x,y),key)
    if not e.alive: return True
    ratio=max(0.,min(1.,e.hp/e.max_hp)); w=150
    pygame.draw.rect(screen,(50,28,30),(x-w//2,y-102,w,10))
    pygame.draw.rect(screen,(225,48,47),(x-w//2,y-102,int(w*ratio),10))
    pygame.draw.rect(screen,(226,198,128),(x-w//2,y-102,w,10),2)
    label=font.render(f'{e.name} [{int(e.hp)}/{e.max_hp}]',True,(255,215,100))
    screen.blit(label,label.get_rect(center=(x,y-120)))
    if e.enraged:
        label=font.render('CUỒNG NỘ!',True,(255,100,65)); screen.blit(label,label.get_rect(center=(x,y+83)))
    return True
