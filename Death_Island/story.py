import pygame
from pathlib import Path
STORY_ASSETS = Path(__file__).resolve().parent / "assets" / "story"

STORY_BACKGROUNDS = {
    1: ["island.jpg", "disaster.jpg", "beach.jpg"],
    2: ["forest.jpg", "forest.jpg"],
    3: ["laboratory.jpg", "laboratory.jpg"],
    4: ["titan.jpg", "titan.jpg"],
    "ending": ["rescue.jpg", "laboratory.jpg"]
}

# =====================================
# NOI DUNG COT TRUYEN
# =====================================

STORIES = {
    1: [
        (
            "NĂM 2045",
            "Một tổ chức quân sự bí mật đã xây dựng "
            "phòng thí nghiệm trên một hòn đảo biệt lập. "
            "Tại đây, dự án OMEGA được tiến hành nhằm "
            "tạo ra những chiến binh vượt giới hạn con người."
        ),
        (
            "THẢM HỌA OMEGA",
            "Một sự cố nghiêm trọng khiến virus đột biến "
            "phát tán khắp hòn đảo. Các sinh vật trở nên "
            "hung dữ. Mọi liên lạc với thế giới bên ngoài "
            "đột ngột biến mất."
        ),
        (
            "ALEX",
            "Trực thăng của đội trinh sát gặp sự cố "
            "khi tiếp cận hòn đảo. Alex tỉnh dậy "
            "trên một bãi biển hoang vắng. "
            "Nhiệm vụ duy nhất lúc này là sống sót!"
        )
    ],

    2: [
        (
            "RỪNG ĐỘT BIẾN",
            "Alex tiến sâu vào khu rừng. Những sinh vật "
            "ở đây đã bị biến đổi bởi một loại virus "
            "chưa từng được biết đến."
        ),
        (
            "TÍN HIỆU BÍ ẨN",
            "Thiết bị GPS phát hiện một tín hiệu yếu "
            "phát ra từ phòng thí nghiệm. "
            "Có lẽ vẫn còn người sống sót trên đảo."
        )
    ],

    3: [
        (
            "PHÒNG THÍ NGHIỆM BÍ MẬT",
            "Alex tìm thấy những tài liệu mật về "
            "dự án OMEGA. Các thí nghiệm trên con người "
            "đã tạo ra sinh vật đột biến X-09."
        ),
        (
            "SỰ THẬT KINH HOÀNG",
            "X-09 không phải sinh vật nguy hiểm nhất. "
            "Một chiến binh mang tên TITAN OMEGA "
            "đang tồn tại tại căn cứ quân sự."
        )
    ],

    4: [
        (
            "CĂN CỨ QUÂN SỰ BỎ HOANG",
            "Alex đã đến khu vực cuối cùng. "
            "Đội giải cứu đang chờ tín hiệu "
            "từ bãi đáp trực thăng."
        ),
        (
            "TRẬN CHIẾN CUỐI CÙNG",
            "TITAN OMEGA xuất hiện và chặn đường thoát. "
            "Alex phải sử dụng toàn bộ sức mạnh "
            "để đánh bại sinh vật nguy hiểm nhất hòn đảo."
        )
    ],

    "ending": [
        (
            "CHIẾN THẮNG",
            "TITAN OMEGA đã bị tiêu diệt. "
            "Alex đã đến được bãi đáp trực thăng "
            "và được đội cứu hộ đưa ra khỏi hòn đảo."
        ),
        (
            "BÍ MẬT CHƯA KẾT THÚC",
            "Khi trực thăng rời đi, một tín hiệu "
            "bí ẩn lại xuất hiện từ phòng thí nghiệm. "
            "Liệu dự án OMEGA đã thực sự kết thúc?"
        )
    ]
}


# =====================================
# HE THONG HIEN THI COT TRUYEN
# =====================================

class StorySystem:

    def __init__(self):

        self.active = False
        self.pages = []
        self.page_index = 0

        self.visible_chars = 0.0
        self.text_speed = 45
        
        self.story_id = None
        self.background_cache = {}
        self.fade_alpha = 255.0
        self.fade_duration = 0.35
        self.fade_phase = "in"
        self.title_font = pygame.font.Font(
            r"C:\Windows\Fonts\timesbd.ttf", 46
        )

        self.text_font = pygame.font.Font(
            r"C:\Windows\Fonts\times.ttf", 30
        )

        self.small_font = pygame.font.Font(
            r"C:\Windows\Fonts\times.ttf", 22
        )

    # Bat dau cot truyen
    def start(self, story_id):
    
        self.story_id = story_id
        self.pages = STORIES.get(story_id, [])
        self.page_index = 0
        self.visible_chars = 0.0
        self.active = bool(self.pages)

        self.fade_alpha = 255.0
        self.fade_phase = "in"
    # Cap nhat hieu ung chu

    def update(self, dt):

        if not self.active:
            return

        fade_speed = 255 / self.fade_duration

        # Fade In
        if self.fade_phase == "in":

            self.fade_alpha = max(
                0,
                self.fade_alpha - fade_speed * dt
            )

            if self.fade_alpha <= 0:
                self.fade_phase = "none"

            return

        # Fade Out
        if self.fade_phase == "out":

            self.fade_alpha = min(
                255,
                self.fade_alpha + fade_speed * dt
            )

            if self.fade_alpha >= 255:

                self.page_index += 1
                self.visible_chars = 0.0

                if self.page_index >= len(self.pages):

                    self.active = False
                    self.fade_phase = "none"
                    return

                self.fade_phase = "in"

            return

        # Hieu ung chu xuat hien dan
        _, content = self.pages[self.page_index]

        self.visible_chars = min(
            len(content),
            self.visible_chars + self.text_speed * dt
        )

    # Chuyen loi thoai
    def advance(self):
    
        if not self.active:
            return

        # Khong chuyen canh khi dang Fade
        if self.fade_phase != "none":
            return

        _, content = self.pages[self.page_index]

        # Hien thi het chu neu dang chay
        if self.visible_chars < len(content):

            self.visible_chars = len(content)
            return

        # Bat dau hieu ung Fade Out
        self.fade_phase = "out"
        self.fade_alpha = 0.0
    # Tu dong xuong dong
    def wrap_text(self, content, max_width):

        words = content.split()
        lines = []
        current = ""

        for word in words:

            test = current + " " + word
            test = test.strip()

            if self.text_font.size(test)[0] <= max_width:

                current = test

            else:

                if current:
                    lines.append(current)

                current = word

        if current:
            lines.append(current)

        return lines
    def get_background(self, size):
    
        backgrounds = STORY_BACKGROUNDS.get(
            self.story_id, []
        )

        if self.page_index >= len(backgrounds):
            return None

        filename = backgrounds[self.page_index]
        path = STORY_ASSETS / filename

        if not path.exists():
            return None

        key = (filename, size)

        if key not in self.background_cache:

            try:
                image = pygame.image.load(
                    str(path)
                ).convert()

                image = pygame.transform.smoothscale(
                    image, size
                )

                self.background_cache[key] = image

            except (pygame.error, OSError) as error:

                print("Loi tai anh:", error)
                return None

        return self.background_cache[key]
    # Ve giao dien cot truyen
    def draw(self, screen):

        if not self.active:
            return

        width, height = screen.get_size()

        screen.fill((8, 15, 13))

        # Nen gradient
        for y in range(height):

            color = (
                8 + y * 12 // height,
                15 + y * 18 // height,
                13 + y * 10 // height
            )

            pygame.draw.line(
                screen, color,
                (0, y), (width, y)
            )
        # Hinh nen Cinematic
        background = self.get_background(
            (width, height)
        )

        if background is not None:

            screen.blit(background, (0, 0))

            # Lop phu toi de chu de doc
            overlay = pygame.Surface(
                (width, height),
                pygame.SRCALPHA
            )

            overlay.fill((0, 0, 0, 155))
            screen.blit(overlay, (0, 0))
        # Khung ngoai
        pygame.draw.rect(
            screen,
            (190, 160, 75),
            (30, 30, width - 60, height - 60),
            2,
            border_radius=12
        )

        # Ten game
        game_title = self.small_font.render(
            "HÒN ĐẢO TỬ THẦN | DEATH ISLAND",
            True,
            (150, 190, 130)
        )

        screen.blit(
            game_title,
            game_title.get_rect(
                center=(width // 2, 85)
            )
        )

        title, content = self.pages[self.page_index]

        # Tieu de canh
        title_surface = self.title_font.render(
            title, True, (245, 205, 100)
        )

        screen.blit(
            title_surface,
            title_surface.get_rect(
                center=(width // 2, 170)
            )
        )

        pygame.draw.line(
            screen,
            (160, 135, 65),
            (150, 220),
            (width - 150, 220),
            2
        )

        # Hieu ung chu xuat hien dan
        remaining = int(self.visible_chars)

        lines = self.wrap_text(
            content, width - 260
        )

        y = 280

        for line in lines:

            visible_line = line[:max(0, remaining)]

            surface = self.text_font.render(
                visible_line,
                True,
                (225, 230, 220)
            )

            screen.blit(surface, (130, y))

            remaining -= len(line) + 1
            y += 45

        # So trang
        page_text = self.small_font.render(
            f"{self.page_index + 1} / {len(self.pages)}",
            True,
            (200, 175, 100)
        )

        screen.blit(
            page_text,
            page_text.get_rect(
                center=(width // 2, height - 130)
            )
        )

        # Huong dan
        hint = self.small_font.render(
            "ENTER / SPACE: Tiếp tục",
            True,
            (160, 210, 150)
        )

        screen.blit(
            hint,
            hint.get_rect(
                center=(width // 2, height - 75)
            )
        )
        # Hieu ung Fade In / Fade Out
        if self.fade_alpha > 0:

            fade_surface = pygame.Surface(
                (width, height)
            )

            fade_surface.fill((0, 0, 0))

            fade_surface.set_alpha(
                int(self.fade_alpha)
            )

            screen.blit(fade_surface, (0, 0))