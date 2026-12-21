import math


LEVELS = {
    1: {
        "name": "BÃI BIỂN CHẾT CHÓC",
        "player_spawn": (640, 360),
        "enemy_spawn": (850, 480),
        "gps_target": (900, 250),
        "enemy_name": "Cua đột biến",
        "enemy_type": "crab"
    },

    2: {
        "name": "RỪNG ĐỘT BIẾN",
        "player_spawn": (150, 360),
        "enemy_spawn": (850, 400),
        "gps_target": (1100, 300),
        "enemy_name": "Sói đột biến",
        "enemy_type": "wolf"
    },

    3: {
        "name": "PHÒNG THÍ NGHIỆM BÍ MẬT",
        "player_spawn": (150, 360),
        "enemy_spawn": (850, 360),
        "gps_target": (1150, 300),
        "enemy_name": "Người đột biến X-09",
        "enemy_type": "mutant"
    },

    4: {
        "name": "CĂN CỨ QUÂN SỰ BỎ HOANG",
        "player_spawn": (150, 360),
        "enemy_spawn": (650, 380),
        "gps_target": (1120, 510),
        "enemy_name": "TITAN Ω",
        "enemy_type": "titan"
    }
}

class LevelManager:

    def __init__(self):
        self.current_level = 1
        self.completed_levels = set()
        self.gps_radius = 45

    # Lay thong tin man choi
    def get_level_data(self):
        return LEVELS[self.current_level]

    # Lay ten man choi
    def get_level_name(self):
        data = self.get_level_data()

        return (
            f"MÀN {self.current_level} - "
            f"{data['name']}"
        )

    # Khoang cach den muc tieu GPS
    def get_gps_distance(self, player):

        target_x, target_y = (
            self.get_level_data()["gps_target"]
        )

        return math.hypot(
            player.position.x - target_x,
            player.position.y - target_y
        )

    # Hien thi nhiem vu hien tai
    def get_mission(self, player, enemy, inventory):
        # Nhiem vu cuoi cung cua man 4
        if self.current_level == 4:

            if 4 in self.completed_levels:
                return "Giải cứu thành công!"

            if enemy.alive:
                return "Tiêu diệt Boss TITAN OMEGA"

            if inventory.get("GPS DEVICE", 0) <= 0:
                return "Chế tạo thiết bị GPS"

            if not player.gps_active:
                return "Nhấn G để tìm điểm giải cứu"

            if self.get_gps_distance(player) > self.gps_radius:
                return "Di chuyển đến bãi đáp trực thăng"

            return "Đã đến điểm giải cứu!"

        if self.current_level not in (1, 2, 3):
            return "Khám phá khu vực mới"

        if enemy.alive:
            return f"Tiêu diệt {enemy.name.lower()}"

        if inventory.get("GPS DEVICE", 0) <= 0:
            return "Thu thập nguyên liệu và chế tạo GPS"

        if not player.gps_active:
            return "Nhấn G để kích hoạt GPS"

        if self.get_gps_distance(player) > self.gps_radius:
            return "Di chuyển đến mục tiêu GPS"

        return "Hoàn thành nhiệm vụ!"

    # Kiem tra dieu kien hoan thanh man
    def can_complete(self, player, enemy, inventory):

        if self.current_level not in (1, 2, 3, 4):
            return False
        if player.hp <= 0:
            return False

        if enemy.alive:
            return False

        if inventory.get("GPS DEVICE", 0) <= 0:
            return False

        if not player.gps_active:
            return False

        return (
            self.get_gps_distance(player)
            <= self.gps_radius
        )

    # Chuyen sang man tiep theo
    def next_level(self, player, enemy, inventory):
    
        if not self.can_complete(
            player, enemy, inventory
        ):
            return False

        # Ghi nhan hoan thanh man hien tai
        self.completed_levels.add(
            self.current_level
        )

        # Kiem tra man tiep theo
        if self.current_level + 1 not in LEVELS:
            return False

        # Chuyen sang man tiep theo
        self.current_level += 1

        print(
            f"Đã chuyển sang {self.get_level_name()}"
        )

        return True

    # Dat lai khi bat dau game moi
    def reset(self):

        self.current_level = 1
        self.completed_levels.clear()