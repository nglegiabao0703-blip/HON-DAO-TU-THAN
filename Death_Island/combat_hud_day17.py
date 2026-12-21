"""Day 17.11: cosmetic encounter HUD. No changes to gameplay or audio."""
import math
from functools import lru_cache


def clamp(value, lo=0., hi=1.):
    return max(lo, min(hi, value))


class CombatHUD:
    def __init__(self):
        self.encounter = None
        self.shake_enabled = True
        self._reset()
        self._scratch = None

    def _reset(self):
        self.phase = None
        self.wave = 0
        self.rage = False
        self.slam = self.dash = self.orb = False
        self.notice = ''
        self.notice_left = self.notice_duration = 0.
        self.shake_left = 0.
        self.trail = 1.
        self.active = False

    def announce(self, notice, duration, shake=0.):
        self.notice, self.notice_left, self.notice_duration = notice, duration, duration
        self.shake_left = max(self.shake_left, shake)

    def update(self, encounter, dt, active=True):
        if self.encounter is not encounter:
            self.encounter = encounter
            self._reset()
        self.active = active
        if not active:
            return
        dt = clamp(dt, 0., .05)
        self.notice_left = max(0., self.notice_left-dt)
        self.shake_left = max(0., self.shake_left-dt)
        c, b = encounter.core, encounter.boss
        phase = c.phase
        if phase == 'wave_active' and c.wave_index != self.wave:
            self.announce('wave', 1.1)
        elif phase == 'wave_ready' and self.phase != phase and c.wave_index:
            self.announce('wave_clear', .8)
        elif phase == 'boss_active' and self.phase != phase:
            self.announce('arrival', 1.15, .22)
            self.trail = self.ratio(b)
        elif phase == 'boss_defeated' and self.phase != phase:
            self.announce('victory', 1.6, .16)
        self.phase, self.wave = phase, c.wave_index
        if phase == 'boss_active':
            rage = bool(getattr(b, 'enraged', False))
            slam = getattr(b, 'slam_flash', 0.) > 0
            dash = bool(getattr(b, 'dash_active', False))
            orb = getattr(b, 'orb_position', None) is not None
            if rage and not self.rage:
                self.announce('rage', 1.15, .22)
            if (slam and not self.slam) or (dash and not self.dash) or (orb and not self.orb):
                self.shake_left = max(self.shake_left, .18)
            self.rage, self.slam, self.dash, self.orb = rage, slam, dash, orb
            ratio = self.ratio(b)
            self.trail = max(ratio, self.trail-dt*.65)
        elif phase == 'boss_defeated':
            self.trail = 0.

    @staticmethod
    def ratio(boss):
        return clamp(boss.hp / max(1, boss.max_hp))

    def warning(self):
        c, b = self.encounter.core, self.encounter.boss
        if c.phase != 'boss_active':
            return None
        for attr, name in (('slam_warning', 'ĐẬP ĐẤT'), ('dash_warning', 'LAO NHANH'), ('orb_warning', 'CẦU NĂNG LƯỢNG')):
            remaining = getattr(b, attr, 0.)
            if remaining > 0:
                return name, remaining
        return None

    def mission(self, fallback):
        c = self.encounter.core
        if c.boss_defeated:
            return fallback
        if c.boss_ready:
            return 'Chuẩn bị đối đầu Boss!'
        if c.boss_spawned:
            return 'Tiêu diệt Boss để tiếp tục nhiệm vụ'
        return 'Tiêu diệt quái phụ để mở khóa Boss'

    def banner(self):
        if not self.active:
            return None
        c, b = self.encounter.core, self.encounter.boss
        if c.boss_ready:
            return ('CẢNH BÁO BOSS', f'{b.name.upper()}  •  {max(0., 1.5-self.encounter.wait):.1f}s', 'danger')
        if self.notice_left <= 0:
            return None
        if self.notice == 'arrival':
            return ('BOSS XUẤT HIỆN', b.name.upper(), 'danger')
        if self.notice == 'rage':
            return ('BOSS CUỒNG NỘ', 'Cẩn thận! Sức mạnh Boss đã tăng', 'danger')
        if self.notice == 'victory':
            return ('ĐÃ TIÊU DIỆT BOSS', b.name.upper(), 'gold')
        if self.notice == 'wave_clear':
            return ('HOÀN THÀNH ĐỢT QUÁI', f'{c.kills}/{c.total} quái đã bị tiêu diệt', 'gold')
        if self.notice == 'wave':
            return (f'ĐỢT QUÁI {c.wave_index}/{len(c.spec.waves)}', 'Chuẩn bị chiến đấu', 'gold')
        return None

    def victory_ready(self, encounter):
        # Keep the victory notice visible for at least 1 second before level transition.
        # Existing GPS and final boss death-animation conditions remain mandatory.
        return (self.encounter is encounter and self.phase == 'boss_defeated'
                and self.notice == 'victory' and self.notice_left <= .6)

    def shake_offset(self):
        if not self.active or not self.shake_enabled or self.shake_left <= 0:
            return (0, 0)
        amplitude = min(3., self.shake_left*15.)
        return (round(math.sin(self.shake_left*110)*amplitude), round(math.cos(self.shake_left*87)*amplitude))

    def draw_world(self, screen, bounds):
        """Draw cosmetic boss ring then shake ONLY arena pixels. Never moves game objects."""
        if not self.active:
            return
        import pygame
        c, boss = self.encounter.core, self.encounter.boss
        if c.phase == 'boss_active' and self.notice == 'arrival' and self.notice_left > 0:
            progress = 1-self.notice_left/self.notice_duration
            radius = int(boss.radius+12+progress*50)
            x,y = map(int,boss.position)
            pygame.draw.circle(screen,(220,125,55),(x,y),radius,2)
            pygame.draw.circle(screen,(238,185,90),(x,y),max(1,radius-8),1)
        dx,dy = self.shake_offset()
        if not (dx or dy):
            return
        area = pygame.Rect(bounds).clip(screen.get_rect())
        if area.width <= 6 or area.height <= 6:
            return
        # Cached scratch surface. Crop a small margin so edges never show black gaps.
        if self._scratch is None or self._scratch.get_size() != area.size:
            self._scratch = pygame.Surface(area.size).convert(screen)
        self._scratch.blit(screen,(0,0),area)
        inner = area.inflate(-6,-6)
        source = pygame.Rect(3-dx,3-dy,inner.width,inner.height)
        screen.blit(self._scratch,inner.topleft,source)

    def draw(self, screen):
        """Draw fixed HUD; call after world effects, before modal windows and camera."""
        import pygame
        c,b = self.encounter.core,self.encounter.boss
        w = screen.get_width()
        width = min(650,w-620)
        if width < 280:
            return
        x,y = (w-width)//2,108
        bg=(15,23,25); line=(73,85,82); white=(235,238,230)
        gold=(232,194,108); red=(245,118,88); green=(127,217,160)
        panel=pygame.Rect(x,y,width,55)
        pygame.draw.rect(screen,bg,panel,border_radius=7)
        pygame.draw.rect(screen,line,panel,1,border_radius=7)
        bar=pygame.Rect(x+14,y+30,width-28,12)
        warning=self.warning()
        if c.boss_spawned:
            if c.boss_defeated:
                left='BOSS ĐÃ BỊ TIÊU DIỆT'; right='0 HP'; color=green
            else:
                left=b.name.upper(); right=f'{max(0,math.ceil(b.hp))}/{b.max_hp} HP'; color=red
            text(screen,left,18,color,(x+14,y+5),'topleft')
            text(screen,right,16,white,(x+width-14,y+6),'topright')
            pygame.draw.rect(screen,(46,37,38),bar,border_radius=4)
            trail=max(self.ratio(b),self.trail)
            fill(screen,bar,trail,(191,130,72))
            fill(screen,bar,self.ratio(b),(190,49,48))
            if getattr(b,'enemy_type','') in ('mutant','titan'):
                marker=bar.x+round(bar.width*.3)
                pygame.draw.line(screen,gold,(marker,bar.y),(marker,bar.bottom-1),2)
            if self.active and warning:
                name,remaining=warning
                text(screen,f'{name}  •  {remaining:.1f}s',13,red,(x+width//2,y+48))
            elif not c.boss_defeated and getattr(b,'enraged',False):
                text(screen,'CUỒNG NỘ',13,red,(x+width//2,y+48))
        else:
            text(screen,f'ĐỢT {c.wave_index}/{len(c.spec.waves)}',18,gold,(x+14,y+5),'topleft')
            text(screen,f'QUÁI ĐÃ HẠ  {c.kills}/{c.total}',16,white,(x+width-14,y+6),'topright')
            # One segment per minion; use wave boundaries for stronger visual rhythm.
            gap=4; segment=(bar.width-gap*(c.total-1))//max(1,c.total)
            for i in range(c.total):
                rect=pygame.Rect(bar.x+i*(segment+gap),bar.y,segment,bar.height)
                pygame.draw.rect(screen,gold if i<c.kills else (48,59,58),rect,border_radius=3)
            if c.boss_ready:
                text(screen,'BOSS SẮP XUẤT HIỆN',13,red,(x+width//2,y+48))
        banner=self.banner()
        if banner:
            headline,sub,style=banner
            color=red if style=='danger' else gold
            rect=pygame.Rect(w//2-260,175,520,60)
            pygame.draw.rect(screen,bg,rect,border_radius=8)
            pygame.draw.rect(screen,color,rect,2,border_radius=8)
            pygame.draw.rect(screen,color,(rect.x,rect.y+8,5,44),border_radius=2)
            text(screen,headline,23,color,(w//2,rect.y+19))
            text(screen,sub,17,white,(w//2,rect.y+43))


def fill(screen, rect, ratio, color):
    import pygame
    width=round(rect.width*clamp(ratio))
    if width:
        pygame.draw.rect(screen,color,(rect.x,rect.y,width,rect.height),border_radius=min(4,width//2))


@lru_cache(maxsize=8)
def font(size):
    import pygame
    from pathlib import Path
    path=Path('C:/Windows/Fonts/arialbd.ttf')
    return pygame.font.Font(str(path),size) if path.is_file() else pygame.font.SysFont('dejavusans',size,bold=True)


@lru_cache(maxsize=160)
def rendered(value,size,color):
    return font(size).render(value,True,color)


def text(screen,value,size,color,pos,anchor='center'):
    surface=rendered(value,size,color)
    screen.blit(surface,surface.get_rect(**{anchor:pos}))
