import time
import threading
import colorsys
import math
from rpi_ws281x import PixelStrip, Color

# Cube:Bit configuration
# Edit SIDE_SIZE to match your physical cube (e.g. 3 for 3x3x3, 4 for 4x4x4, 5 for 5x5x5)
SIDE_SIZE = 5 
LED_COUNT = SIDE_SIZE * SIDE_SIZE * SIDE_SIZE
LED_PIN = 18          # GPIO pin connected to the pixels (18 uses PWM!).
LED_FREQ_HZ = 800000  # LED signal frequency in hertz (usually 800khz)
LED_DMA = 10          # DMA channel to use for generating signal (try 10)
LED_BRIGHTNESS = 50   # Set to 0 for darkest and 255 for brightest
LED_INVERT = False    # True to invert the signal
LED_CHANNEL = 0       # set to '1' for GPIOs 13, 19, 41, 45 or 53

class CubeController:
    def __init__(self, size=SIDE_SIZE):
        self.size = size
        self.led_count = size * size * size
        self.buffer_count = 10 # Extra padding pixels to flush latching on last LEDs
        self.strip = PixelStrip(self.led_count + self.buffer_count, LED_PIN, LED_FREQ_HZ, LED_DMA, LED_INVERT, LED_BRIGHTNESS, LED_CHANNEL)
        
        try:
            self.strip.begin()
            self._hardware_available = True
        except RuntimeError:
            print("Warning: Failed to initialize WS281x. Are you running as root (sudo)?")
            print("Running in mock mode for development.")
            self._hardware_available = False

        self.current_animation = None
        self.running = False
        self._thread = None
        
        self.clear()

    def get_index(self, x, y, z):
        """Map 3D coordinates (x, y, z) to 1D LED index."""
        if x < 0 or x >= self.size or y < 0 or y >= self.size or z < 0 or z >= self.size:
            return -1
        
        # Zig-Zag wiring on each layer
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

    def clear(self):
        self.stop_animation()
        for i in range(self.led_count + self.buffer_count):
            if self._hardware_available:
                self.strip.setPixelColor(i, Color(0,0,0))
        self.show()

    def fill(self, color):
        self.stop_animation()
        for i in range(self.led_count):
            if self._hardware_available:
                self.strip.setPixelColor(i, color)
        self.show()

    # --- Animations ---

    def start_animation(self, name):
        self.stop_animation()
        self.running = True
        
        algorithms = {
            "rainbow": self._anim_rainbow_fade,
            "layers": self._anim_layer_colours,
            "strobe": self._anim_strobe
        }
        
        if name in algorithms:
            self._thread = threading.Thread(target=algorithms[name])
            self._thread.start()
        else:
            self.running = False

    def stop_animation(self):
        self.running = False
        if self._thread:
            self._thread.join()

    def _anim_rainbow_fade(self):
        """Smoothly transitions all LEDs through the rainbow colors."""
        hue = 0.0
        while self.running:
            r, g, b = [int(x * 255) for x in colorsys.hsv_to_rgb(hue, 1.0, 1.0)]
            c = Color(r, g, b)
            for i in range(self.led_count):
                if self._hardware_available:
                    self.strip.setPixelColor(i, c)
            self.show()
            hue = (hue + 0.01) % 1.0
            time.sleep(0.05)

    def _anim_layer_colours(self):
        """Colors each Z layer distinctly, moving Top to Bottom."""
        hue_offset = 0.0
        while self.running:
            for z in range(self.size):
                layer_hue = (hue_offset + (z / self.size)) % 1.0
                r, g, b = [int(x * 255) for x in colorsys.hsv_to_rgb(layer_hue, 1.0, 1.0)]
                c = Color(r, g, b)
                for y in range(self.size):
                    for x in range(self.size):
                        # Top to bottom index mapping
                        self.set_pixel(x, y, self.size - 1 - z, c) 
            self.show()
            hue_offset = (hue_offset - 0.05) % 1.0
            time.sleep(0.1)

    def _anim_strobe(self):
        """Flash white aggressively."""
        while self.running:
            for i in range(self.led_count):
                if self._hardware_available:
                    self.strip.setPixelColor(i, Color(255, 255, 255))
            self.show()
            time.sleep(0.05)
            
            if not self.running: break
            
            for i in range(self.led_count):
                if self._hardware_available:
                    self.strip.setPixelColor(i, Color(0, 0, 0))
            self.show()
            time.sleep(0.05)

# Singleton cube for Flask
cube = CubeController()
