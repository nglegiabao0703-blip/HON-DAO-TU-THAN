"""Death Island - Alex sprite animation (day 16, foundation).
No gameplay logic and no imports from main/player.
Run directly to test with synthetic sprite sheets, not final character art.
"""
from dataclasses import dataclass
from pathlib import Path
import math
import pygame
import alex_frame_cache as _alex_cache

DIRECTIONS = ("down", "left", "right", "up")
ASSET_DIR = Path(__file__).resolve().parent / "assets" / "characters" / "alex" / "animations"


@dataclass
class AnimationClip:
    frames: dict
    fps: float
    loop: bool
    count: int


class AlexAnimator:
    def __init__(self, draw_size=(64, 64)):
        self.draw_size = draw_size
        self.clips = {}
        self.state = None
        self.direction = "down"
        self.elapsed = 0.0

    def load_sheet(self, state, filename, frame_count, fps,
                   frame_size=(96, 96), loop=True):
        """One column per frame; rows: down, left, right, up."""
        if frame_count < 1 or not math.isfinite(fps) or fps <= 0:
            raise ValueError("Invalid frame count or FPS")
        path = Path(filename)
        if not path.is_absolute():
            path = ASSET_DIR / path
        cache_key = _alex_cache.key_for(path, frame_count, frame_size,
                                        self.draw_size, pygame.display.get_surface())
        cached = _alex_cache.get(cache_key)
        if cached is not None:
            self.clips[state] = AnimationClip(cached, fps, loop, frame_count)
            if self.state is None or self.state == state:
                self.play(state, restart=True)
            return
        sheet = pygame.image.load(str(path))
        if pygame.display.get_surface() is not None:
            sheet = sheet.convert_alpha()
        w, h = frame_size
        expected = (w * frame_count, h * len(DIRECTIONS))
        if sheet.get_size() != expected:
            raise ValueError(f"{path.name}: expected {expected}, got {sheet.get_size()}")
        frames = {}
        for row, direction in enumerate(DIRECTIONS):
            frames[direction] = []
            for col in range(frame_count):
                frame = sheet.subsurface((col*w, row*h, w, h)).copy()
                if frame.get_size() != self.draw_size:
                    frame = pygame.transform.smoothscale(frame, self.draw_size)
                frames[direction].append(frame)
        _alex_cache.put(cache_key, frames)
        self.clips[state] = AnimationClip(frames, fps, loop, frame_count)
        if self.state is None or self.state == state:
            self.play(state, restart=True)

    def set_facing(self, vector):
        x, y = vector
        if abs(x) + abs(y) < 0.0001:
            return
        if abs(x) > abs(y):
            self.direction = "right" if x > 0 else "left"
        else:
            self.direction = "down" if y > 0 else "up"

    def play(self, state, restart=False):
        if state not in self.clips:
            raise KeyError(f"Animation not loaded: {state}")
        if self.state != state or restart:
            self.state = state
            self.elapsed = 0.0

    def update(self, dt):
        if self.state is None:
            return
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("dt must be a non-negative number")
        clip = self.clips[self.state]
        duration = clip.count / clip.fps
        self.elapsed += dt
        if clip.loop:
            self.elapsed %= duration
        else:
            self.elapsed = min(self.elapsed, duration)

    @property
    def frame_index(self):
        if self.state is None:
            return 0
        clip = self.clips[self.state]
        return min(clip.count - 1, int(self.elapsed * clip.fps))

    @property
    def finished(self):
        if self.state is None:
            return False
        clip = self.clips[self.state]
        return not clip.loop and self.elapsed >= clip.count / clip.fps

    def draw(self, screen, position):
        if self.state is None:
            return None
        frame = self.clips[self.state].frames[self.direction][self.frame_index]
        rect = frame.get_rect(center=(round(position[0]), round(position[1])))
        screen.blit(frame, rect)
        return rect


def self_test():
    from tempfile import TemporaryDirectory
    # Test frames are colored squares. No actual art is generated or installed.
    checks = 0
    def check(name, condition):
        nonlocal checks
        if not condition:
            raise AssertionError(name)
        checks += 1
        print(f"{name}: PASS")

    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.png"
        sheet = pygame.Surface((48, 64), pygame.SRCALPHA)
        for row in range(4):
            for col in range(3):
                sheet.fill((30+row*45, 30+col*60, 100, 255), (col*16,row*16,16,16))
        pygame.image.save(sheet, str(path))
        animator = AlexAnimator(draw_size=(16,16))
        animator.load_sheet("idle", path, 3, 10, frame_size=(16,16))
        check("LOAD 4 DIRECTIONS", all(len(v)==3 for v in animator.clips["idle"].frames.values()))
        animator.set_facing((1,0))
        check("FACING RIGHT", animator.direction == "right")
        animator.set_facing((0,0))
        check("KEEP LAST FACING", animator.direction == "right")
        animator.update(0.11)
        check("FRAME ADVANCE", animator.frame_index == 1)
        animator.play("idle")
        check("NO UNWANTED RESTART", animator.frame_index == 1)
        animator.update(0.22)
        check("LOOP", animator.frame_index == 0)
        animator.load_sheet("attack", path, 3, 10, frame_size=(16,16), loop=False)
        animator.play("attack")
        animator.update(1.0)
        check("ONE SHOT FINISH", animator.finished and animator.frame_index == 2)
        screen = pygame.Surface((64,64), pygame.SRCALPHA)
        rect = animator.draw(screen,(32,32))
        check("DRAW AND CENTER", rect.center == (32,32) and tuple(screen.get_at((32,32))) == (120,150,100,255))
    print(f"RESULT: {checks} / 8")
    print("ALEX ANIMATION CORE TEST COMPLETE!")


if __name__ == "__main__":
    self_test()
