"""Visual-only X-09 animation, driven by existing combat timers."""
from pathlib import Path
import math
import time
import pygame
from day17_balance import SLAM_WARNING

ASSET_DIR=Path(__file__).resolve().parent/'assets/characters/mutant_boss/animations'
DIRECTIONS=('down','left','right','up')
CLIPS=('idle','walk','attack','charge','slam','rage','hurt','death')
SIZE=144
_cache=None
_failed=False

class MutantVisual:
    def __init__(self):
        self.facing='down'; self.phase=0.; self.moving=False
        self.attack=0.; self.hurt=0.; self.rage=0.; self.dead_at=None
        self.warning=0.; self.flash=0.; self.was_enraged=False
    def step(self, dt, enemy, player, pos_before, attack_before):
        dt=max(0.,dt); self.phase+=dt
        self.moving=enemy.position.distance_to(pos_before)>.05
        self.attack=max(0.,self.attack-dt); self.hurt=max(0.,self.hurt-dt); self.rage=max(0.,self.rage-dt)
        delta=player.position-enemy.position
        if not (self.warning or self.flash or self.attack) and abs(delta.x)+abs(delta.y)>.001:
            self.facing=('right' if delta.x>0 else 'left') if abs(delta.x)>abs(delta.y) else ('down' if delta.y>0 else 'up')
        if enemy.enraged and not self.was_enraged: self.rage=.60
        self.was_enraged=enemy.enraged
        self.warning=enemy.slam_warning; self.flash=enemy.slam_flash
        if enemy.attack_timer>attack_before+.00001: self.attack=.36
    def damaged(self, alive):
        if alive: self.hurt=.20
        elif self.dead_at is None: self.dead_at=time.monotonic()
    def frame(self, now=None):
        if self.dead_at is not None:
            t=(time.monotonic() if now is None else now)-self.dead_at
            return None if t>=.85 else ('death',self.facing,max(0,min(5,int(t/.85*6))))
        if self.warning>0: return 'charge',self.facing,max(0,min(5,int((1-self.warning/SLAM_WARNING)*6)))
        if self.flash>0: return 'slam',self.facing,max(0,min(5,int((1-self.flash/.5)*6)))
        if self.hurt>0: return 'hurt',self.facing,min(5,max(0,int((.20-self.hurt)*30)))
        if self.attack>0: return 'attack',self.facing,min(5,2+int((.36-self.attack)*12))
        if self.rage>0: return 'rage',self.facing,min(5,max(0,int((.60-self.rage)*10)))
        return ('walk' if self.moving else 'idle'),self.facing,int(self.phase*(9 if self.moving else 6))%6

def load_frames():
    global _cache,_failed
    if _cache is not None or _failed: return _cache
    try:
        frames={}
        for clip in CLIPS:
            sheet=pygame.image.load(str(ASSET_DIR/(clip+'.png'))).convert_alpha()
            if sheet.get_size()!=(960,640): raise ValueError('Bad X-09 sheet: '+clip)
            for row,d in enumerate(DIRECTIONS):
                for i in range(6): frames[clip,d,i]=pygame.transform.smoothscale(sheet.subsurface((i*160,row*160,160,160)),(SIZE,SIZE))
        _cache=frames
    except (OSError,ValueError,pygame.error) as exc:
        _failed=True; print('X-09 ART FALLBACK:',exc)
    return _cache

def draw_mutant_sprite(enemy,screen,font):
    key=enemy._mutant_visual.frame()
    if key is None: return True
    frames=load_frames()
    if frames is None: return False
    x,y=map(int,enemy.position); image=frames[key]
    if enemy.alive:
        pygame.draw.ellipse(screen,(24,30,25),(x-43,y+28,86,19))
        if enemy.enraged:
            pulse=43+int(4*math.sin(enemy._mutant_visual.phase*9))
            pygame.draw.circle(screen,(235,85,55),(x,y),pulse,3)
    screen.blit(image,image.get_rect(center=(x,y-1)))
    if not enemy.alive: return True
    ratio=max(0.,min(1.,enemy.hp/enemy.max_hp)); w=120
    pygame.draw.rect(screen,(50,28,30),(x-w//2,y-77,w,9))
    pygame.draw.rect(screen,(225,48,47),(x-w//2,y-77,int(w*ratio),9))
    pygame.draw.rect(screen,(226,198,128),(x-w//2,y-77,w,9),1)
    label=font.render(f'{enemy.name} [{int(enemy.hp)}/{enemy.max_hp}]',True,(255,215,100))
    screen.blit(label,label.get_rect(center=(x,y-91)))
    if enemy.enraged:
        label=font.render('CUỒNG NỘ!',True,(255,100,65)); screen.blit(label,label.get_rect(center=(x,y+52)))
    return True
