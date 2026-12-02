"""Spectrum test: prints the 84 bars in the shell, one line per frame.

One digit per bar (0 = empty .. 9 = full height), octave edges marked with |,
then the loudest bar in dBFS and the time of sample().
At the start it measures once how long capture, FFT and bars take.
Use the dBFS value to set the gate: in silence it should stay below gate_db.

Needs microphone.py, fft.py and spectrum.py on the board.
"""
import time
import machine
from machine import Pin
from spectrum import Spectrum

FS = 16000
N = 1024
OVERCLOCK = False       # True = run the CPU at 250 MHz instead of 125 MHz

if OVERCLOCK:
    machine.freq(250_000_000)

# Pico W: regulator to PWM mode (removes the ~8.7 kHz interference)
Pin("WL_GPIO1", Pin.OUT).value(1)

spectrum = Spectrum(fs=FS, n=N)

# timing breakdown (average of 5 frames)
t_cap = t_fft = t_all = 0
for _ in range(5):
    t0 = time.ticks_us()
    spectrum.mic.capture()
    t1 = time.ticks_us()
    spectrum.fft.compute(spectrum.mic.buf)
    t2 = time.ticks_us()
    spectrum.sample()
    t3 = time.ticks_us()
    t_cap += time.ticks_diff(t1, t0)
    t_fft += time.ticks_diff(t2, t1)
    t_all += time.ticks_diff(t3, t2)
t_cap //= 5000
t_fft //= 5000
t_all //= 5000
print("CPU %d MHz, N = %d" % (machine.freq() // 1_000_000, N))
print("capture %d ms | fft %d ms | bars %d ms | sample() total %d ms -> %.1f fps" % (
    t_cap, t_fft, t_all - t_cap - t_fft, t_all, 1000 / t_all))
print()

labels = ["62.5", "125", "250", "500", "1k", "2k", "4k", "8k"]
print("".join(l + " " * (13 - len(l)) for l in labels))

while True:
    t0 = time.ticks_ms()
    spectrum.sample()
    t1 = time.ticks_ms()

    bars = spectrum.get_bars()
    line = ""
    for i in range(len(bars)):
        if i % 12 == 0:
            line += "|"
        line += str(bars[i] * 9 // spectrum.height)
    print("%s| top %d dBFS | %d ms" % (line, spectrum.top_db, time.ticks_diff(t1, t0)))