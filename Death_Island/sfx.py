
import pygame
from pathlib import Path
import math
import wave
import struct


class SFXSystem:

    def __init__(self):

        self.enabled = False
        self.muted = False

        self.sfx_volume = 0.65
        self.music_volume = 0.35

        self.sounds = {}
        self.current_music = None

        self.audio_path = (
            Path(__file__).resolve().parent
            / "assets" / "audio"
        )

        self.sfx_path = self.audio_path / "sfx"
        self.music_path = self.audio_path / "music"

        self.sfx_path.mkdir(
            parents=True, exist_ok=True
        )

        self.music_path.mkdir(
            parents=True, exist_ok=True
        )

        try:

            if not pygame.mixer.get_init():

                pygame.mixer.init(
                    frequency=44100,
                    size=-16,
                    channels=2,
                    buffer=512
                )

            pygame.mixer.set_num_channels(16)

            self.enabled = True

            print("AUDIO SYSTEM: READY")

        except pygame.error as error:

            print("AUDIO SYSTEM ERROR:", error)

    # ==================================
    # NAP AM THANH
    # ==================================

    def load_sound(self, name, filename):

        if not self.enabled:
            return False

        path = self.sfx_path / filename

        if not path.is_file():

            print("MISSING SOUND:", filename)
            return False

        try:

            sound = pygame.mixer.Sound(str(path))

            sound.set_volume(
                0 if self.muted else self.sfx_volume
            )

            self.sounds[name] = sound

            return True

        except pygame.error as error:

            print("LOAD SOUND ERROR:", error)
            return False

    # ==================================
    # NAP TOAN BO 15 AM THANH
    # ==================================

    def load_all_sounds(self):

        sound_files = {
            "ATTACK": "sword_slash.wav",
            "HIT": "hit.wav",
            "ENERGY SHIELD": "shield.wav",
            "SHIELD HIT": "shield_hit.wav",
            "SHOCKWAVE": "shockwave.wav",
            "TIME SLOW": "time_slow.wav",
            "ULTIMATE": "ultimate.wav",
            "NPC INTERACT": "npc_interact.wav",
            "DIALOGUE": "dialogue.wav",
            "ITEM PICKUP": "item_pickup.wav",
            "CRAFT SUCCESS": "craft_success.wav",
            "PLAYER HURT": "player_hurt.wav",
            "LEVEL UP": "level_up.wav",
            "BOSS DEFEAT": "boss_defeat.wav",
            "VICTORY": "victory.wav"
        }

        loaded = 0

        for name, filename in sound_files.items():

            if self.load_sound(name, filename):

                loaded += 1

        print("AUDIO LOADED:", loaded, "/ 15")

        return loaded

    # ==================================
    # PHAT HIEU UNG
    # ==================================

    def play(self, name):

        if not self.enabled or self.muted:
            return False

        sound = self.sounds.get(name)

        if sound is None:
            return False

        return sound.play() is not None

    # ==================================
    # PHAT NHAC NEN
    # ==================================

    def play_music(self, filename):

        if not self.enabled:
            return False

        path = self.music_path / filename

        if not path.is_file():
            return False

        if (
            self.current_music == filename
            and pygame.mixer.music.get_busy()
        ):
            return True

        try:

            pygame.mixer.music.load(str(path))

            pygame.mixer.music.set_volume(
                0 if self.muted else self.music_volume
            )

            pygame.mixer.music.play(-1)
            pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)

            self.current_music = filename

            return True

        except pygame.error as error:

            print("MUSIC ERROR:", error)

            self.current_music = None

            return False

    def stop_music(self):

        if self.enabled:

            pygame.mixer.music.stop()

        self.current_music = None

    # ==================================
    # DIEU CHINH AM LUONG
    # ==================================

    def set_sfx_volume(self, volume):

        self.sfx_volume = round(max(0.0, min(1.0, volume)), 4)

        for sound in self.sounds.values():

            sound.set_volume(
                0 if self.muted else self.sfx_volume
            )

    def set_music_volume(self, volume):

        self.music_volume = round(max(0.0, min(1.0, volume)), 4)

        if self.enabled:

            pygame.mixer.music.set_volume(
                0 if self.muted else self.music_volume
            )

    # ==================================
    # BAT TAT AM THANH
    # ==================================

    def toggle_mute(self):

        self.muted = not self.muted

        if self.enabled and self.muted:

            pygame.mixer.stop()

        self.set_sfx_volume(
            self.sfx_volume
        )

        self.set_music_volume(
            self.music_volume
        )

        return self.muted

    # ==================================
    # DIEU KHIEN BANG BAN PHIM
    # ==================================

    def handle_key(self, key):

        if key == pygame.K_m:

            self.toggle_mute()

            if self.muted:
                return "Đã tắt âm thanh"

            return "Đã bật âm thanh"

        elif key == pygame.K_F6:

            self.set_sfx_volume(
                self.sfx_volume - 0.1
            )

        elif key == pygame.K_F7:

            self.set_sfx_volume(
                self.sfx_volume + 0.1
            )

        elif key == pygame.K_F8:

            self.set_music_volume(
                self.music_volume - 0.1
            )

        elif key == pygame.K_F9:

            self.set_music_volume(
                self.music_volume + 0.1
            )

        else:

            return None

        return (
            f"SFX: {round(self.sfx_volume * 100)}% | "
            f"Nhạc: {round(self.music_volume * 100)}%"
            + (" (Tắt tiếng - nhấn M)" if self.muted else "")
        )

    # ==================================
    # DUNG TOAN BO AM THANH
    # ==================================

    def stop_all(self):

        if self.enabled:

            pygame.mixer.stop()

        self.stop_music()


# ======================================
# TAO AM THANH KIEM THU
# ======================================

def create_test_sound(path):

    sample_rate = 44100
    duration = 0.8
    frames = bytearray()

    total_samples = int(
        sample_rate * duration
    )

    for i in range(total_samples):

        t = i / sample_rate

        envelope = max(
            0, 1 - t / duration
        )

        sample = (
            math.sin(2 * math.pi * 440 * t)
            + 0.35 * math.sin(
                2 * math.pi * 880 * t
            )
        )

        value = int(
            sample * envelope * 12000
        )

        frames.extend(
            struct.pack("<h", value)
        )

    with wave.open(str(path), "wb") as audio:

        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(frames)


# ======================================
# KIEM THU AUDIO MANAGER
# ======================================

if __name__ == "__main__":

    pygame.init()

    sfx = SFXSystem()

    try:

        if sfx.enabled:

            loaded = sfx.load_all_sounds()

            print("TOTAL SOUNDS:", loaded)

            if sfx.play("ATTACK"):

                print("TEST SOUND: PLAYING")

                pygame.time.wait(1000)

                if loaded == 15:

                    print("AUDIO TEST COMPLETE!")

            else:

                print("TEST SOUND: FAILED")

        else:

            print("AUDIO DEVICE NOT AVAILABLE")

    finally:

        sfx.stop_all()

        pygame.quit()
