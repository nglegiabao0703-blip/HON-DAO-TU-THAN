"""Day 17.1: pure encounter progression. No pygame or game-side imports.
Host is responsible for actual enemy creation, update, drawing and EXP delivery.
"""
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class EncounterSpec:
    waves: tuple[int, ...]
    hp: int
    damage: int
    exp: int
    speed: int


# Proposed tuning, not measured gameplay balance.
SPECS = MappingProxyType({
    1: EncounterSpec((2, 2), 30, 4, 25, 75),
    2: EncounterSpec((2, 2), 55, 7, 25, 120),
    3: EncounterSpec((2, 2, 1), 85, 10, 30, 90),
    4: EncounterSpec((3, 3), 120, 12, 35, 100),
})


@dataclass(frozen=True)
class SpawnTicket:
    token: tuple[int, int, int, int]
    level: int
    wave: int
    hp: int
    damage: int
    exp: int
    speed: int


class EncounterWaves:
    """One instance per run. Call reset for each stage/restart.
    Tickets are unique within the instance, even across resets.
    Only call defeated for a confirmed death, not despawn or removal.
    Boss state is independent of mission/crafting completion.
    """
    def __init__(self, level=1):
        self._generation = 0
        self.reset(level)

    def reset(self, level):
        if level not in SPECS:
            raise ValueError('level must be 1..4')
        self._generation += 1
        self.level = level
        self.spec = SPECS[level]
        self.wave_index = 0
        self.kills = 0
        self._active = {}
        self._boss_spawned = False
        self._boss_defeated = False

    @property
    def total(self):
        return sum(self.spec.waves)

    @property
    def active(self):
        return tuple(self._active.values())

    @property
    def boss_ready(self):
        return self.kills == self.total and not self._active and not self._boss_spawned

    @property
    def boss_spawned(self):
        return self._boss_spawned

    @property
    def boss_defeated(self):
        return self._boss_defeated

    @property
    def phase(self):
        if self._boss_defeated:
            return 'boss_defeated'
        if self._boss_spawned:
            return 'boss_active'
        if self.boss_ready:
            return 'boss_ready'
        if self._active:
            return 'wave_active'
        return 'wave_ready'

    def start_next_wave(self):
        """Allocate a whole wave once. Repeated calls do not spawn duplicates."""
        if self.phase != 'wave_ready' or self.wave_index >= len(self.spec.waves):
            return ()
        self.wave_index += 1
        result = []
        for slot in range(self.spec.waves[self.wave_index - 1]):
            ticket = SpawnTicket((self._generation, self.level, self.wave_index, slot), self.level,
                                 self.wave_index, self.spec.hp, self.spec.damage, self.spec.exp, self.spec.speed)
            self._active[ticket.token] = ticket
            result.append(ticket)
        return tuple(result)

    def defeated(self, token):
        """Return EXP exactly once for an active minion; 0 for stale/duplicate token."""
        ticket = self._active.pop(token, None)
        if ticket is None:
            return 0
        self.kills += 1
        return ticket.exp

    def mark_boss_spawned(self):
        """Host calls once after successfully creating the boss."""
        if not self.boss_ready:
            return False
        self._boss_spawned = True
        return True

    def mark_boss_defeated(self):
        """Host confirms actual boss death; does not award EXP or advance level."""
        if not self._boss_spawned or self._boss_defeated:
            return False
        self._boss_defeated = True
        return True
