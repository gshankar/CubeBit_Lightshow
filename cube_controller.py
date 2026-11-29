import colorsys
import math
import threading
import time

try:
    import numpy as np
    import pyaudio

    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

from rpi_ws281x import Color, PixelStrip

from fonts import get_char_grid

SIDE_SIZE = 5
LED_COUNT = SIDE_SIZE * SIDE_SIZE * SIDE_SIZE
LED_PIN = 18
LED_FREQ_HZ = 800000
LED_DMA = 10
LED_BRIGHTNESS = 50
LED_INVERT = False
LED_CHANNEL = 0


class CubeController:
    def __init__(self, size=SIDE_SIZE):
        self.size = size
        self.led_count = size * size * size
        self.buffer_count = 10
        self.strip = PixelStrip(
            self.led_count + self.buffer_count,
            LED_PIN,
            LED_FREQ_HZ,
            LED_DMA,
            LED_INVERT,
            LED_BRIGHTNESS,
            LED_CHANNEL,
        )
        self.speed_multiplier = 1.0

        try:
            self.strip.begin()
            self._hardware_available = True
        except RuntimeError:
            print("Warning: Failed to initialize WS281x. Running in mock mode.")
            self._hardware_available = False

        self.current_animation = None
        self.running = False
        self._thread = None
        self.clear()

    def get_index(self, x, y, z):
        if x < 0 or x >= self.size or y < 0 or y >= self.size or z < 0 or z >= self.size:
            return -1
        if y % 2 == 0:
            layer_idx = (y * self.size) + x
        else:
            layer_idx = (y * self.size) + (self.size - 1 - x)
        return (z * self.size * self.size) + layer_idx

    def set_pixel(self, x, y, z, color):
        idx = self.get_index(x, y, z)
        if idx >= 0 and self._hardware_available:
            self.strip.setPixelColor(idx, color)

    def show(self):
        if self._hardware_available:
            self.strip.show()

    def _clear_buffer(self):
        for i in range(self.led_count + self.buffer_count):
            if self._hardware_available:
                self.strip.setPixelColor(i, Color(0, 0, 0))

    def clear(self):
        self.stop_animation()
        self._clear_buffer()
        self.show()
        time.sleep(0.01)
        self.show()

    def fill(self, color):
        self.stop_animation()
        for i in range(self.led_count):
            if self._hardware_available:
                self.strip.setPixelColor(i, color)
        self.show()
        time.sleep(0.01)
        self.show()

    def start_animation(self, name, **kwargs):
        self.clear()
        self.running = True

        algorithms = {
            "rainbow": self._anim_rainbow_fade,
            "layers": self._anim_layer_colours,
            "strobe": self._anim_strobe,
            "layer_up_white": self._anim_layer_up_white,
            "layer_up_colour": self._anim_layer_up_colour,
            "single_snake": self._anim_single_snake,
            "cw_cascade": self._anim_cw_cascade,
            "rainbow_shake": self._anim_rainbow_shake,
            "audio_react": self._anim_audio_react,
            "text_scroller": lambda: self._anim_text_scroller(kwargs.get("text", "")),
        }

        if name in algorithms:
            if name == "audio_react" and not PYAUDIO_AVAILABLE:
                self.running = False
                return False, "Audio microphone (pyaudio) not initialized."
            self._thread = threading.Thread(target=algorithms[name])
            self._thread.start()
            return True, ""
        else:
            self.running = False
            return False, "Animation not found"

    def stop_animation(self):
        self.running = False
        if self._thread:
            self._thread.join()
            self._thread = None
            time.sleep(0.05)

    def _anim_rainbow_fade(self):
        hue = 0.0
        while self.running:
            r, g, b = [int(x * 255) for x in colorsys.hsv_to_rgb(hue, 1.0, 1.0)]
            c = Color(r, g, b)
            for i in range(self.led_count):
                if self._hardware_available:
                    self.strip.setPixelColor(i, c)
            self.show()
            hue = (hue + 0.01) % 1.0
            time.sleep(0.05 * self.speed_multiplier)

    def _anim_layer_colours(self):
        hue_offset = 0.0
        while self.running:
            for z in range(self.size):
                layer_hue = (hue_offset + (z / self.size)) % 1.0
                r, g, b = [int(x * 255) for x in colorsys.hsv_to_rgb(layer_hue, 1.0, 1.0)]
                c = Color(r, g, b)
                for y in range(self.size):
                    for x in range(self.size):
                        self.set_pixel(x, y, self.size - 1 - z, c)
            self.show()
            hue_offset = (hue_offset - 0.05) % 1.0
            time.sleep(0.1 * self.speed_multiplier)

    def _anim_strobe(self):
        while self.running:
            for i in range(self.led_count):
                if self._hardware_available:
                    self.strip.setPixelColor(i, Color(255, 255, 255))
            self.show()
            time.sleep(0.05 * self.speed_multiplier)
            if not self.running:
                break
            for i in range(self.led_count):
                if self._hardware_available:
                    self.strip.setPixelColor(i, Color(0, 0, 0))
            self.show()
            time.sleep(0.05 * self.speed_multiplier)

    def _anim_layer_up_white(self):
        while self.running:
            for z in range(self.size):
                self._clear_buffer()
                for x in range(self.size):
                    for y in range(self.size):
                        self.set_pixel(x, y, z, Color(255, 255, 255))
                self.show()
                time.sleep(0.15 * self.speed_multiplier)
                if not self.running:
                    break

    def _anim_layer_up_colour(self):
        hue = 0.0
        while self.running:
            for z in range(self.size):
                self._clear_buffer()
                r, g, b = [int(v * 255) for v in colorsys.hsv_to_rgb(hue, 1.0, 1.0)]
                c = Color(r, g, b)
                for x in range(self.size):
                    for y in range(self.size):
                        self.set_pixel(x, y, z, c)
                self.show()
                hue = (hue + 0.1) % 1.0
                time.sleep(0.15 * self.speed_multiplier)
                if not self.running:
                    break

    def _anim_single_snake(self):
        hue = 0.0
        while self.running:
            for i in range(self.led_count):
                self._clear_buffer()
                if self._hardware_available:
                    # Draw the snake head + 4 trailing body segments
                    for tail_idx in range(5):
                        # Wrap cleanly around the cube using modulo
                        pixel_idx = (i - tail_idx) % self.led_count
                        # Decrement brightness by 15% for each segment (1.0, 0.85, 0.70, 0.55, 0.40)
                        brightness = 1.0 - (0.15 * tail_idx)
                        r, g, b = [
                            int(v * 255 * brightness) for v in colorsys.hsv_to_rgb(hue, 1.0, 1.0)
                        ]
                        self.strip.setPixelColor(pixel_idx, Color(r, g, b))
                self.show()
                hue = (hue + 0.02) % 1.0
                time.sleep(0.01 * self.speed_multiplier)
                if not self.running:
                    break

    def _draw_letter(self, letter, z, color):
        s = self.size - 1
        if letter == "C":
            for i in range(self.size):
                self.set_pixel(0, i, z, color)
                self.set_pixel(i, 0, z, color)
                self.set_pixel(i, s, z, color)
        elif letter == "W":
            for i in range(self.size):
                self.set_pixel(0, i, z, color)
                self.set_pixel(s, i, z, color)
                self.set_pixel(i, s, z, color)
            self.set_pixel(self.size // 2, self.size // 2, z, color)

    def _anim_cw_cascade(self):
        colors = [Color(255, 0, 0), Color(0, 0, 255)]
        letters = ["C", "W"]
        while self.running:
            for letter_idx, letter in enumerate(letters):
                c = colors[letter_idx]
                for z in range(self.size - 1, -1, -1):
                    self._clear_buffer()
                    self._draw_letter(letter, z, c)
                    self.show()
                    time.sleep(0.2 * self.speed_multiplier)
                    if not self.running:
                        break
                if not self.running:
                    break

    def _get_perimeter(self):
        s = self.size - 1
        points = []
        for x in range(s):
            points.append((x, 0))
        for y in range(s):
            points.append((s, y))
        for x in range(s, 0, -1):
            points.append((x, s))
        for y in range(s, 0, -1):
            points.append((0, y))
        return points

    def _anim_rainbow_shake(self):
        perimeter = self._get_perimeter()
        offset = 0.0
        while self.running:
            self._clear_buffer()
            for z in range(self.size):
                for i, (x, y) in enumerate(perimeter):
                    hue = (float(i) / len(perimeter) + offset) % 1.0
                    r, g, b = [int(v * 255) for v in colorsys.hsv_to_rgb(hue, 1.0, 1.0)]
                    self.set_pixel(x, y, z, Color(r, g, b))
            self.show()
            offset = (offset + 0.05) % 1.0
            time.sleep(0.05 * self.speed_multiplier)

    def _anim_text_scroller(self, text):
        hue = 0.0
        text += "  "  # Add padding
        while self.running:
            for char in text:
                grid = get_char_grid(char)
                r, g, b = [int(v * 255) for v in colorsys.hsv_to_rgb(hue, 1.0, 1.0)]
                c = Color(r, g, b)
                for z in range(self.size - 1, -1, -1):
                    self._clear_buffer()
                    for y in range(5):
                        for x in range(5):
                            if grid[y][x]:
                                offset = max(0, (self.size - 5) // 2)
                                self.set_pixel(x + offset, y + offset, z, c)
                    self.show()
                    time.sleep(0.15 * self.speed_multiplier)
                    if not self.running:
                        break
                hue = (hue + 0.2) % 1.0
                if not self.running:
                    break

    def _anim_audio_react(self):
        if not PYAUDIO_AVAILABLE:
            return
        CHUNK, FORMAT, CHANNELS, RATE = 512, pyaudio.paInt16, 1, 44100
        p = pyaudio.PyAudio()
        try:
            stream = p.open(
                format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK
            )
        except OSError:
            print("Microphone error!")
            self.fill(Color(255, 0, 0))
            p.terminate()
            return

        while self.running:
            try:
                data = np.frombuffer(
                    stream.read(CHUNK, exception_on_overflow=False), dtype=np.int16
                )
                rms = math.sqrt(np.mean(data.astype(np.float32) ** 2))
                vol = max(0, rms - 50)
                level = min(self.size, int(vol / 400))  # Simple threshold

                self._clear_buffer()
                for z in range(level):
                    c = Color(0, 255, 0)
                    if z >= self.size - 2:
                        c = Color(255, 0, 0)
                    elif z >= self.size // 2:
                        c = Color(255, 255, 0)
                    for x in range(self.size):
                        for y in range(self.size):
                            self.set_pixel(x, y, z, c)
                self.show()
            except Exception:
                pass
            time.sleep(0.01)  # Reactivity remains fast

        stream.stop_stream()
        stream.close()
        p.terminate()


cube = CubeController()
