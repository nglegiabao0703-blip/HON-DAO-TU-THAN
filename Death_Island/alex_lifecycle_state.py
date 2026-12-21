"""Clock-based visual events, independent of gameplay and pygame."""
class LifecycleState:
    def __init__(self):
        self.level = None
        self.level_at = None
        self.death_at = None
        self.victory_at = None

    def observe(self, hp, level, now):
        if hp <= 0:
            if self.death_at is None:
                self.death_at = now
            self.level_at = None
            self.victory_at = None
        elif self.death_at is not None:
            self.death_at = self.level_at = self.victory_at = None
        elif self.level is not None and level > self.level:
            self.level_at = now
        elif self.level is not None and level < self.level:
            self.level_at = self.victory_at = None
        self.level = level

    def victory(self, active, now):
        if not active or self.death_at is not None:
            self.victory_at = None
        elif self.victory_at is None:
            self.victory_at = now

    @staticmethod
    def age(start, now):
        return None if start is None else max(0., now-start)
