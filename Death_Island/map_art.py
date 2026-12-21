"""Static map artwork for Final Edition. No combat or collision changes."""
from pathlib import Path
import pygame

ASSET_DIR = Path(__file__).resolve().parent / 'assets' / 'maps' / 'final'
MAP_NAMES = ('beach', 'forest', 'laboratory', 'military')


def poison_cells(rect, predicate, step=4):
    """Sample the game's actual poison predicate at cell centres."""
    cells = set()
    for y in range(rect.top, rect.bottom, step):
        for x in range(rect.left, rect.right, step):
            cx = min(x + step / 2, rect.right - 1)
            cy = min(y + step / 2, rect.bottom - 1)
            if predicate(pygame.Vector2(cx, cy)):
                cells.add((x, y))
    return cells


def mark_poison(surface, rect, predicate, step=4):
    cells = poison_cells(rect, predicate, step)
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    for x, y in cells:
        edge = any((x+dx, y+dy) not in cells for dx,dy in ((step,0),(-step,0),(0,step),(0,-step)))
        color = (155, 242, 62, 205) if edge else (94, 162, 28, 100)
        pygame.draw.rect(overlay, color, (x,y,min(step,rect.right-x),min(step,rect.bottom-y)))
    surface.blit(overlay, (0,0))
    return len(cells)


def load_map(name, fallback, poison_predicate=None, play_area=None):
    """Run once at startup; keep legacy art if asset or hazard mask fails."""
    try:
        if name not in MAP_NAMES:
            raise ValueError('Unknown map')
        size = fallback.get_size()
        image = pygame.image.load(str(ASSET_DIR / (name+'.png'))).convert()
        if image.get_size() != size:
            image = pygame.transform.smoothscale(image, size).convert()
        if name == 'forest':
            if poison_predicate is None or play_area is None:
                raise ValueError('Forest requires the original poison predicate')
            count = mark_poison(image, play_area, poison_predicate)
            if not count:
                raise ValueError('No poison cells detected; preserving legacy forest')
        print('MAP ART:', name, 'READY')
        return image
    except Exception as error:
        print('MAP ART:', name, 'LEGACY FALLBACK:', error)
        return fallback
