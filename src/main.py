from machine import Pin

from audio.spectrum import Spectrum
from ledstrip import LedStrip, LedStripDisplayMode
from nokiadisplay import NokiaDisplay, NokiaDisplayMode

SPECTRUM_MAX_LEVEL = 30
MIC_PIN_NUM = 26
LED_PIN_NUM = 16


def main():
  # Force the Pico W 3.3V buck-boost regulator into PWM mode to eliminate the
  # ~8.7 kHz switching ripple on ADC_VREF (which otherwise aliases near 8 kHz).
  Pin("WL_GPIO1", Pin.OUT).value(1)

  spectrum = Spectrum(pin=MIC_PIN_NUM, height=SPECTRUM_MAX_LEVEL)

  strip = LedStrip(
      pin=LED_PIN_NUM,
      num_leds=40,
      mode=LedStripDisplayMode.SINGLE_COLOR_INTENSITY,
      color=(0, 128, 255),
      max_level=SPECTRUM_MAX_LEVEL,
  )

  lcd = NokiaDisplay(
      mode=NokiaDisplayMode.BARS,
      max_level=SPECTRUM_MAX_LEVEL,
      rotate_180=True,
  )

  while True:
    spectrum.sample()
    bars = spectrum.get_bars()
    strip.display(spectrum_bars=bars, mode="mean")
    lcd.display(spectrum_bars=bars, mode="mean")


if __name__ == "__main__":
  main()
