# MicroPython project running on RP Pico W for the BPC-DE2 26/27Z, BUT FEEC

## Task and motivation

Create an audio spectrum analyzer utilizing a microphone module, SPI
display module an a NeoPixel LED strip.

## Use cases

- Locating noise sources, a hum is a shown as a peak.
- Early warning for machines: new peaks mean wear.
- A live demonstration of the FFT: sound in, spectrum out.

## Audio Spectrum Analyzer

### Hardware wiring

![Hardware wiring diagram](/readme_assets/schematic_white_background.svg)

|   RP Pico W   | Micorphone Module (MAX4466) |
|:-------------:|:---------------------------:|
|      3V3      |             VCC             |
| GPIO26 (ADC0) |             OUT             |
|     AGND      |             GND             |

| RP Pico W | Nokia 5110 Module |
|---------:|:-----------------:|
|   3.3V    |        VCC        |
|    GP2    |        RST        |
|    GP3    |        CS         |
|    GP4    |        D/C        |
|   GP11    |        DIN        |
|   GP10    |        CLK        |
|   3.3V    |        VCC        |
|   GP15    |        BL         |
|    GND    |        GND        |

| RP Pico W | NeoPixel LED Strip |
|-----------|--------------------|
| GP16      | DATA               |

| RP Pico W | 10k Potentiometer |
|-----------|-------------------|
| GP 27     | Middle pin        |
| VCC/GND   | Outer pins        |

External 3.3V power supply will be used for powering the LED Strip. It
will share GND with the RP Pico W for common ground.

### BOM and Modules used

| Module name                     | Qty | Docs/Datasheet                                                                                                                   |
|---------------------------------|-----|----------------------------------------------------------------------------------------------------------------------------------|
| Raspberry Pi Pico W             | 1   | [datasheet](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008312-DS-3-pico-w-datasheet.pdf) |
| MAX4466 Microphone module       | 1   | [datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX4465-MAX4469.pdf)                             |
| Nokia 5110 module               | 1   | [datasheet](https://cdn.sparkfun.com/assets/b/1/b/e/f/Nokia5110.pdf)                                                             |
| NeoPixel Strip (WS2812 LEDs)    | 1   | [datasheet](https://www.alldatasheet.com/datasheet-pdf/pdf/1179113/WORLDSEMI/WS2812B.html)                                       |
| External 3.3VDC power supply    | 1   | Any external 3.3VDC PS can be used which has enough power for the LEDs                                                           |
| 10k potentiometer (panel mount) | 1   | [link](https://www.adafruit.com/product/562)                                                                                     |

Note: We used a NeoPixel strip whith 40 LEDs. A longer or a shorter
one can be used as well. Also, we used some jumper wires and a
breadboard for the prototype.

### Program flow

At this stage, the program runs sequentially on a single core (`Core
0`) and does not yet use the RP Pico's second core. Each iteration
follows a straightforward pipeline:

1. **Capture:** Read a burst of microphone samples into the buffer.
2. **Analyze:** Compute the FFT, calculate band energies in dBFS, and
   normalize bar heights.
3. **Display:** Draw the updated bar heights to the screen.

#### Why single-core for now
Although `capture()` and FFT processing block the loop during each
frame, keeping everything on one core makes the early architecture
simpler and easier to maintain:

* **Clearer control flow and debugging:** Execution order is
  deterministic, making timing, frame rates, and errors easier to
  trace.
* **No concurrency hazards yet:** Avoiding `_thread` and cross-core
  queues eliminates lock management, race conditions, and accidental
  in-place buffer mutation while rendering.
* **Easy future split:** Because sampling, FFT calculation, and
  display drawing are already separated by step, moving capture/FFT
  onto `Core 1` can be done later on if needed.

### Tooling and micropython libraries in use

Micropython version used: [1.29.0](https://docs.micropython.org/en/v1.29.0/)

For tooling the command line tool
[mpremote](https://docs.micropython.org/en/latest/reference/mpremote.html)
is used, as well as the [Thonny IDE](https://thonny.org/).

#### Libraries in use so far:

- [MicroPython PCD8544](https://github.com/mcauser/micropython-pcd8544)
- [Micropython built-in neopixel library](https://docs.micropython.org/en/latest/library/neopixel.html)

### Proposed code organization

- Decoupled modules, with clean APIs
- Documentation in code of classes, methods, functions
- Clean main loop
- If a module uses multiple source files it should have a dedicated directory under /src

### Roles of team members

The specific roles might change, or team memebers chould work, help and
contribute to other parts of the project, as time goes on. 

- Jan Pánik: Implementation of the Audio module
- Matěj Berger: Implementation of the Display module and poster design
- Daniel Kubica: Implementation of the LED controller module and administration of the git repository

### Directory structure

```
├── readme_assets
└── src
    ├── audio
    ├── hardware_modules_test_scripts
    └── lib
```
	
All source code is stored inside `/src`. `/src/lib` is for external
libraries, like the MicroPython Nokia 5110 PCD8544 84x48 LCD driver
library (`/src/lib/pcd8544.py`). `/src/hardware_module_test_scripts`
stores testing scripts for the various hardware modules. Other
directories, like `/src/audio` store functionality of a module which
comprises of multiple files (to not clutter the root /src directory).

### Showcase

<img src="images/IMG_7575.JPEG" alt="Prototype setup" width="600">

*Assembled hardware.*




▶ **[Video demonstration](https://youtube.com/shorts/afoXyt1WijI)**


### Checklist

Week 1:
- [x] Initial repo structure
- [x] Defined team memebr roles
- [x] Wiring proposal and library use

Week 2:
- [x] Testing of hardware modules
- [x] Updated wiring/software diagrams
- [x] Initial class structure/APIs

Week 3:
- [x] Finilized the Spectrum class
- [x] Initial LedStrip class 
- [x] Inital NokiaDisplay class

Week 4:
- [x] Poster
- [x] Finalized workings of software modules
- [x] Updated wiring schematic (KiCad)

---

Authors: Jan Pánik, Matěj Berger, Daniel Kubica 

