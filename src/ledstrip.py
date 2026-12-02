import machine
import neopixel


class LedStripDisplayMode(Enum):
  """Available display modes for :class:`LedStrip`."""

  SINGLE_COLOR_INTENSITY = 1
  MULTI_COLOR = 2


class LedStrip:
  """Control a NeoPixel LED strip to visualize spectrum bar levels.

  :param pin: GPIO pin number connected to the LED strip data line.
  :type pin: int
  :param num_leds: Total number of LEDs on the strip. Defaults to ``40``.
  :type num_leds: int
  :param mode: Display mode for rendering spectrum bars. Defaults to
      :attr:`LedStripDisplayMode.SINGLE_COLOR_INTENSITY`.
  :type mode: LedStripDisplayMode
  :param color: Base ``(r, g, b)`` tuple used in single-color mode. Defaults to
      ``(0, 128, 255)``.
  :type color: tuple[int, int, int]
  :param max_level: Maximum expected integer value in ``spectrum_bars`` used
      to normalize LED brightness. Defaults to ``255``.
  :type max_level: int
  """

  def __init__(
      self,
      pin: int,
      num_leds: int = 40,
      mode: LedStripDisplayMode = LedStripDisplayMode.SINGLE_COLOR_INTENSITY,
      color: tuple[int, int, int] = (0, 128, 255),
      max_level: int = 255,
  ) -> None:
    """Initialize the GPIO pin, NeoPixel strip, and display settings."""
    self._num_leds: int = num_leds
    self._mode: LedStripDisplayMode = mode
    self._color: tuple[int, int, int] = color
    self._max_level: int = max(1, max_level)

    self._led_pin = machine.Pin(pin, machine.Pin.OUT)
    self._np = neopixel.NeoPixel(self._led_pin, self._num_leds)

  def _reduce_numbers(
      self, spectrum_bars: list[int], mode: str = "mean"
  ) -> list[int]:
    """Reduce a list of integer spectrum bar levels to match the strip length.

    Divides ``spectrum_bars`` into contiguous slices mapped across
    ``self._num_leds`` and collapses each slice into a single integer.

    :param spectrum_bars: Integer levels for each frequency or spectrum bar.
    :type spectrum_bars: list[int]
    :param mode: Reduction strategy for each slice, either ``"mean"`` or
        ``"max"``. Defaults to ``"mean"``.
    :type mode: str
    :return: Reduced list of length ``self._num_leds``.
    :rtype: list[int]
    """
    m = len(spectrum_bars)
    if m == 0:
      return [0] * self._num_leds

    out: list[int] = []
    for i in range(self._num_leds):
      start = (i * m) // self._num_leds
      end = ((i + 1) * m) // self._num_leds
      if start >= end:
        start = min(start, m - 1)
        end = start + 1
      chunk = spectrum_bars[start:end]
      if mode == "max":
        out.append(max(chunk))
      else:
        out.append(sum(chunk) // len(chunk))
    return out

  def _show_single(self, spectrum_bars: list[int]) -> None:
    """Render reduced levels as brightness variations of a single color.

    :param spectrum_bars: Reduced integer levels of length ``self._num_leds``.
    :type spectrum_bars: list[int]
    """
    base_r, base_g, base_b = self._color
    for i, level in enumerate(spectrum_bars):
      clamped = max(0, min(self._max_level, level))
      self._np[i] = (
          (base_r * clamped) // self._max_level,
          (base_g * clamped) // self._max_level,
          (base_b * clamped) // self._max_level,
      )

  def _show_multi(self, spectrum_bars: list[int]) -> None:
    """Render reduced levels using multiple colors across the strip.

    :param spectrum_bars: Reduced integer levels of length ``self._num_leds``.
    :type spectrum_bars: list[int]
    """
    # TODO: Implement this

  def display(self, spectrum_bars: list[int], mode: str = "mean") -> None:
    """Reduce ``spectrum_bars``, update LED buffers, and push to the strip.

    :param spectrum_bars: Raw integer spectrum bar values.
    :type spectrum_bars: list[int]
    :param mode: Reduction mode (``"mean"`` or ``"max"``) passed to
        :meth:`_reduce_numbers`. Defaults to ``"mean"``.
    :type mode: str
    """
    reduced = self._reduce_numbers(spectrum_bars, mode=mode)
    if self._mode == LedStripDisplayMode.MULTI_COLOR:
      self._show_multi(reduced)
    else:
      self._show_single(reduced)
    self._np.write()
