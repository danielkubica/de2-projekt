from spectrum import Spectrum
from ledstrip import LedStrip, LedStripDisplayMode

SPECTRUM_MAX_LEVEL = 30
MIC_PIN_NUM = 26
LED_PIN_NUM = 16

def main():
    spectrum = Spectrum(
        pin = MIC_PIN_NUMBER,
        height = SPECTRUM_MAX_LEVEL
    )
    
    strip = LedStrip(
        pin=0,
        num_leds=40,
        mode=LedStripDisplayMode.SINGLE_COLOR_INTENSITY,
        color=(0, 128, 255),
        max_level=,
    )

    # TODO: Add nokiadisplay init

    while True:
        spectrum.sample()
        strip.display(
            spectrum_bars = spectrum.get_bars(),
            mode = "mean"
        )
        # TODO: Add nokiadisplay displaying function
        
    
if __name__ == '__main__':
    main()
