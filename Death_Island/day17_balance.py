"""Day 17.4: proposed difficulty tuning, no rendering or camera dependencies."""
BOSS_STATS = {
    'crab': dict(max_hp=140, damage=10, speed=95),
    'wolf': dict(max_hp=240, damage=14, speed=145),
    'mutant': dict(max_hp=420, damage=20, speed=110, slam_damage=30),
    'titan': dict(max_hp=760, damage=25, speed=130, slam_damage=40,
                  dash_damage=35, orb_damage=30),
}
RAGE_STATS = {
    'mutant': dict(damage=26, speed=145, slam_damage=36),
    'titan': dict(damage=32, speed=155, slam_damage=50, dash_damage=42,
                  dash_speed=620, orb_damage=38, orb_speed=480),
}
SLAM_WARNING = 1.2
DASH_WARNING = 1.0
ORB_WARNING = 1.0


def apply_boss_profile(enemy):
    for name, value in BOSS_STATS.get(enemy.enemy_type, BOSS_STATS['crab']).items():
        setattr(enemy, name, value)


def apply_rage_profile(enemy):
    for name, value in RAGE_STATS.get(enemy.enemy_type, {}).items():
        setattr(enemy, name, value)


def skill_damage(action, level):
    growth = max(0, int(level)-1)
    base, step = {'SHOCKWAVE': (35, 5), 'ULTIMATE': (80, 10)}[action]
    return base + step * growth


def apply_final_boost(player):
    # Only once per Player instance; a new run creates a new Player.
    if getattr(player, '_day17_final_boost', False):
        return False
    player.max_hp += 40
    player.max_mp += 20
    player.base_attack_damage += 5
    player.attack_damage += 5
    player.hp = player.max_hp
    player.mp = player.max_mp
    player._day17_final_boost = True
    return True
