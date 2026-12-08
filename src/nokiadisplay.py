import machine

try:
  import pcd8544
except ImportError:
  from lib import pcd8544


_BITREV = bytes(
    sum(((b >> i) & 1) << (7 - i) for i in range(8)) for b in range(256)
)


class NokiaDisplayMode:
  """Available display modes for :class:`NokiaDisplay`."""

  BARS = 1
  BARS_WITH_PEAKS = 2


class NokiaDisplay:
  """Control a Nokia 5110 (PCD8544) 84x48 LCD to visualize spectrum bar levels.

  :param spi_id: Hardware SPI peripheral ID. Defaults to ``1``.
  :type spi_id: int
  :param sck_pin: GPIO pin number for SPI clock (CLK). Defaults to ``10``.
  :type sck_pin: int
  :param mosi_pin: GPIO pin number for SPI data (DIN). Defaults to ``11``.
  :type mosi_pin: int
  :param rst_pin: GPIO pin number for display reset (RST). Defaults to ``2``.
  :type rst_pin: int
  :param cs_pin: GPIO pin number for chip select (CS). Defaults to ``3``.
  :type cs_pin: int
  :param dc_pin: GPIO pin number for data/command (D/C). Defaults to ``4``.
  :type dc_pin: int
  :param bl_pin: GPIO pin number for backlight (BL), or ``None`` if wired
      directly. Defaults to ``15``.
  :type bl_pin: int | None
  :param baudrate: SPI clock frequency in Hz. Defaults to ``2000000``.
  :type baudrate: int
  :param contrast: Display contrast value (``0x00``-``0x7F``). Defaults to
      ``0x3C``.
  :type contrast: int
  :param mode: Display mode for rendering spectrum bars. Defaults to
      :attr:`NokiaDisplayMode.BARS`.
  :type mode: int
  :param max_level: Maximum expected integer value in ``spectrum_bars`` used
      to scale bar heights. Defaults to ``30``.
  :type max_level: int
  :param rotate_180: Rotate the rendered image by 180 degrees (upside down).
      Defaults to ``False``.
  :type rotate_180: bool
  """

  WIDTH = pcd8544.WIDTH
  HEIGHT = pcd8544.HEIGHT
  _AXIS_Y = HEIGHT - 10  # y=38 baseline, leaving bottom 9px for ticks & labels
  _PLOT_HEIGHT = _AXIS_Y  # y=0..37 (38 pixels) for spectrum bars

  def __init__(
      self,
      spi_id: int = 1,
      sck_pin: int = 10,
      mosi_pin: int = 11,
      rst_pin: int = 2,
      cs_pin: int = 3,
      dc_pin: int = 4,
      bl_pin: int | None = 15,
      baudrate: int = 2_000_000,
      contrast: int = 0x3C,
      mode: int = NokiaDisplayMode.BARS,
      max_level: int = 30,
      rotate_180: bool = False,
  ) -> None:
    """Initialize SPI, control pins, backlight, and the PCD8544 framebuffer."""
    self._mode: int = mode
    self._max_level: int = max(1, max_level)
    self._rotate_180: bool = rotate_180
    self._peaks: list[int] = [0] * self.WIDTH

    self._spi = machine.SPI(
        spi_id,
        baudrate=baudrate,
        polarity=0,
        phase=0,
        sck=machine.Pin(sck_pin),
        mosi=machine.Pin(mosi_pin),
    )
    self._rst = machine.Pin(rst_pin, machine.Pin.OUT)
    self._cs = machine.Pin(cs_pin, machine.Pin.OUT)
    self._dc = machine.Pin(dc_pin, machine.Pin.OUT)
    self._bl = (
        machine.Pin(bl_pin, machine.Pin.OUT, value=1)
        if bl_pin is not None
        else None
    )

    self._lcd = pcd8544.PCD8544_FRAMEBUF(
        self._spi, self._cs, self._dc, self._rst
    )
    self._rot_buf = bytearray(len(self._lcd.buf))
    self._lcd.contrast(contrast, pcd8544.BIAS_1_40, pcd8544.TEMP_COEFF_2)
    self.clear()

  def set_rotate_180(self, rotate: bool) -> None:
    """Enable or disable 180-degree display rotation.

    :param rotate: ``True`` to flip the display upside down, ``False`` for
        normal orientation.
    :type rotate: bool
    """
    self._rotate_180 = rotate

  def set_backlight(self, on: bool) -> None:
    """Turn the LCD backlight on or off if a backlight pin is configured.

    :param on: ``True`` to enable the backlight, ``False`` to disable it.
    :type on: bool
    """
    if self._bl is not None:
      self._bl.value(1 if on else 0)

  def _show(self) -> None:
    """Push the framebuffer to the LCD, flipping 180 degrees if enabled."""
    self._lcd.position(0, 0)
    if not self._rotate_180:
      self._lcd.show()
      return
    src = self._lcd.buf
    dst = self._rot_buf
    last = len(src) - 1
    for i in range(len(src)):
      dst[i] = _BITREV[src[last - i]]
    self._lcd.data(dst)

  def clear(self) -> None:
    """Clear the framebuffer and push the blank frame to the display."""
    self._lcd.fill(0)
    self._show()

  def _reduce_numbers(
      self, spectrum_bars: list[int], mode: str = "mean"
  ) -> list[int]:
    """Resample ``spectrum_bars`` to match the display width in pixels.

    :param spectrum_bars: Integer levels for each frequency or spectrum bar.
    :type spectrum_bars: list[int]
    :param mode: Reduction strategy when downsampling, either ``"mean"`` or
        ``"max"``. Defaults to ``"mean"``.
    :type mode: str
    :return: List of length :attr:`WIDTH` (84).
    :rtype: list[int]
    """
    m = len(spectrum_bars)
    if m == 0:
      return [0] * self.WIDTH
    if m == self.WIDTH:
      return spectrum_bars

    out: list[int] = []
    if m < self.WIDTH:
      for x in range(self.WIDTH):
        out.append(spectrum_bars[(x * m) // self.WIDTH])
      return out

    for x in range(self.WIDTH):
      start = (x * m) // self.WIDTH
      end = ((x + 1) * m) // self.WIDTH
      if start >= end:
        start = min(start, m - 1)
        end = start + 1
      chunk = spectrum_bars[start:end]
      if mode == "max":
        out.append(max(chunk))
      else:
        out.append(sum(chunk) // len(chunk))
    return out

  def _draw_axis(self) -> None:
    """Draw the baseline, octave tick marks (every 12 px), and labels."""
    self._lcd.hline(0, self._AXIS_Y, self.WIDTH, 1)
    for x in range(0, self.WIDTH, 12):
      self._lcd.vline(x, self._AXIS_Y + 1, 2, 1)
    self._lcd.vline(self.WIDTH - 1, self._AXIS_Y + 1, 2, 1)
    self._lcd.text("62", 0, self._AXIS_Y + 2, 1)
    self._lcd.text("1k", 36, self._AXIS_Y + 2, 1)
    self._lcd.text("8k", 68, self._AXIS_Y + 2, 1)

  def _draw_bars(self, columns: list[int], with_peaks: bool = False) -> None:
    """Render scaled spectrum bars and optional decaying peak indicators.

    :param columns: Spectrum values of length :attr:`WIDTH`.
    :type columns: list[int]
    :param with_peaks: Whether to draw and decay 1-pixel peak markers.
    :type with_peaks: bool
    """
    for x, level in enumerate(columns):
      clamped = max(0, min(self._max_level, level))
      bar_h = (clamped * self._PLOT_HEIGHT) // self._max_level
      if bar_h > 0:
        self._lcd.vline(x, self._AXIS_Y - bar_h, bar_h, 1)

      if with_peaks:
        if bar_h >= self._peaks[x]:
          self._peaks[x] = bar_h
        elif self._peaks[x] > 0:
          self._peaks[x] -= 1
        if self._peaks[x] > 0:
          self._lcd.pixel(x, self._AXIS_Y - self._peaks[x], 1)

  def display(self, spectrum_bars: list[int], mode: str = "mean") -> None:
    """Resample ``spectrum_bars``, render to the framebuffer, and update LCD.

    :param spectrum_bars: Raw integer spectrum bar values.
    :type spectrum_bars: list[int]
    :param mode: Reduction mode (``"mean"`` or ``"max"``) passed to
        :meth:`_reduce_numbers`. Defaults to ``"mean"``.
    :type mode: str
    """
    columns = self._reduce_numbers(spectrum_bars, mode=mode)
    self._lcd.fill(0)
    self._draw_axis()
    self._draw_bars(
        columns, with_peaks=(self._mode == NokiaDisplayMode.BARS_WITH_PEAKS)
    )
    self._show()
