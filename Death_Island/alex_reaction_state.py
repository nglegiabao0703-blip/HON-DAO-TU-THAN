"""Visual-only HP observation, independent of Pygame."""
class ReactionState:
    DURATIONS = {'hurt': .32, 'heal': .85}

    def __init__(self):
        self.hp = None
        self.level = None
        self.kind = None
        self.elapsed = 0.0

    def clear(self):
        self.kind = None
        self.elapsed = 0.0

    def observe(self, hp, level, heal_timer):
        previous, previous_level = self.hp, self.level
        self.hp, self.level = hp, level
        if hp <= 0 or (previous_level is not None and level != previous_level):
            self.clear()
        elif previous is not None and hp < previous:
            # Prevent constant rapid retriggering on poison ticks.
            if self.kind != 'hurt' or self.elapsed >= .18:
                self.kind, self.elapsed = 'hurt', 0.0
        elif previous is not None and hp > previous and heal_timer > 0:
            # A successful potion can immediately follow a hit.
            self.kind, self.elapsed = 'heal', 0.0

    def advance(self, dt):
        if self.kind:
            self.elapsed += max(0., dt)
            if self.elapsed >= self.DURATIONS[self.kind]:
                self.clear()

    @property
    def progress(self):
        return min(1., self.elapsed / self.DURATIONS[self.kind]) if self.kind else 0.
