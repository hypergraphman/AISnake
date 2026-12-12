import pygame
import math
import array


class SoundManager:
    def __init__(self):
        self.enabled = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self.sounds = {
                "eat": self._make_tone([(520, 60), (780, 70)], volume=0.25),
                "bonus": self._make_tone([(587, 60), (784, 60), (1046, 110)], volume=0.3),
                "crash": self._make_tone([(220, 120), (140, 180)], volume=0.35),
                "select": self._make_tone([(440, 40)], volume=0.15),
            }
        except pygame.error:
            # Если звуковая карта недоступна, игра продолжит работу без звука
            self.enabled = False
            self.sounds = {}

    def _make_tone(self, notes, volume=0.25):
        """Генерирует ретро-звук из последовательности пар (частота_Гц, длительность_мс)."""
        sample_rate = 44100
        samples = array.array("h")
        amplitude = int(32767 * volume)

        for freq, duration_ms in notes:
            num_samples = int(sample_rate * duration_ms / 1000)
            for i in range(num_samples):
                # Прямоугольная ретро-волна с плавным затуханием в конце ноты
                fade = 1.0 - (i / num_samples) * 0.6
                phase = (i * freq / sample_rate) % 1.0
                val = amplitude if phase < 0.5 else -amplitude
                samples.append(int(val * fade))

        return pygame.mixer.Sound(buffer=samples)

    def play(self, name):
        """Проигрывает звук по его имени."""
        if self.enabled and name in self.sounds:
            self.sounds[name].play()
