"""FFT (radix-2, Cooley-Tukey) for MicroPython."""

import gc
import math
import micropython
from array import array

MODE = "float"      # "float", "int" or "viper"


def reverse_bits(x, bits):
    r = 0
    for _ in range(bits):
        r = (r << 1) | (x & 1)
        x >>= 1
    return r


@micropython.viper
def _fft_viper(x: ptr16, re: ptr32, im: ptr32, rev: ptr16, w: ptr32,
               cs: ptr32, sn: ptr32, n: int, mean: int) -> int:
    p = 0
    i = 0
    while i < n:
        d = int(x[i]) - mean
        if d < 0:
            d = 0 - d
        if d > p:
            p = d
        i += 1
    r = 0
    while (1 << r) < p:
        r += 1

    i = 0
    while i < n:
        j = int(rev[i])
        re[j] = ((int(x[i]) - mean) * w[i]) >> r
        im[j] = 0
        i += 1

    e = 0
    size = 2
    step = n >> 1
    while size <= n:
        m = 0
        i = 0
        while i < n:
            v = re[i]
            if v < 0:
                v = 0 - v
            if v > m:
                m = v
            v = im[i]
            if v < 0:
                v = 0 - v
            if v > m:
                m = v
            i += 1
        sh = 0
        if m >= 4096:
            sh = 1
            e += 1

        half = size >> 1
        start = 0
        while start < n:
            k = 0
            while k < half:
                a = start + k
                b = a + half
                c = cs[k * step]
                s = sn[k * step]
                yr = re[b]
                yi = im[b]
                tr = (c * yr + s * yi) >> 14
                ti = (c * yi - s * yr) >> 14
                xr = re[a]
                xi = im[a]
                re[a] = (xr + tr) >> sh
                im[a] = (xi + ti) >> sh
                re[b] = (xr - tr) >> sh
                im[b] = (xi - ti) >> sh
                k += 1
            start += size
        size <<= 1
        step >>= 1
    return r + e


class FFT:
    """Magnitude spectrum of n real samples (n = power of 2)."""

    def __init__(self, n=512):
        gc.collect()
        self.n = n
        h = n // 2

        bits = 0
        while (1 << bits) < n:
            bits += 1

        self.rev = array('H', bytearray(2 * n))
        for i in range(n):
            self.rev[i] = reverse_bits(i, bits)

        t = 'f' if MODE == "float" else 'i'
        self.cos = array(t, bytearray(4 * h))
        self.sin = array(t, bytearray(4 * h))
        self.window = array(t, bytearray(4 * n))
        self.re = array(t, bytearray(4 * n))
        self.im = array(t, bytearray(4 * n))

        for k in range(h):
            c = math.cos(2 * math.pi * k / n)
            s = math.sin(2 * math.pi * k / n)
            if MODE == "float":
                self.cos[k] = c
                self.sin[k] = s
            else:
                self.cos[k] = int(round(c * 16384))
                self.sin[k] = int(round(s * 16384))
        for i in range(n):
            v = 0.5 - 0.5 * math.cos(2 * math.pi * i / (n - 1))
            if MODE == "float":
                self.window[i] = v
            else:
                self.window[i] = int(round(v * 16384))
        gc.collect()

    def compute(self, samples):
        if MODE == "float":
            return self._float(samples)
        if MODE == "int":
            e = self._int(samples)
        else:
            e = _fft_viper(samples, self.re, self.im, self.rev, self.window,
                           self.cos, self.sin, self.n, sum(samples) // self.n)
        re, im = self.re, self.im
        scale = (1 << e) / 16384
        return [math.sqrt(re[k] * re[k] + im[k] * im[k]) * scale for k in range(self.n // 2)]

    @micropython.native
    def _float(self, samples):
        n = self.n
        re, im = self.re, self.im
        cs, sn = self.cos, self.sin
        rev, w = self.rev, self.window

        mean = sum(samples) / n
        for i in range(n):
            j = rev[i]
            re[j] = (samples[i] - mean) * w[i]
            im[j] = 0.0

        for a in range(0, n, 2):
            xr = re[a]
            yr = re[a + 1]
            re[a] = xr + yr
            re[a + 1] = xr - yr

        size = 4
        while size <= n:
            half = size >> 1
            step = n // size
            for start in range(0, n, size):
                b = start + half
                xr = re[start]
                xi = im[start]
                yr = re[b]
                yi = im[b]
                re[start] = xr + yr
                im[start] = xi + yi
                re[b] = xr - yr
                im[b] = xi - yi
                for k in range(1, half):
                    a = start + k
                    b = a + half
                    c = cs[k * step]
                    s = sn[k * step]
                    yr = re[b]
                    yi = im[b]
                    tr = c * yr + s * yi
                    ti = c * yi - s * yr
                    xr = re[a]
                    xi = im[a]
                    re[a] = xr + tr
                    im[a] = xi + ti
                    re[b] = xr - tr
                    im[b] = xi - ti
            size <<= 1

        return [math.sqrt(re[k] * re[k] + im[k] * im[k]) for k in range(n >> 1)]

    @micropython.native
    def _int(self, samples):
        n = self.n
        re, im = self.re, self.im
        cs, sn = self.cos, self.sin
        rev, w = self.rev, self.window

        mean = sum(samples) // n
        p = 0
        for v in samples:
            d = v - mean
            if d < 0:
                d = -d
            if d > p:
                p = d
        r = 0
        while (1 << r) < p:
            r += 1

        for i in range(n):
            j = rev[i]
            re[j] = ((samples[i] - mean) * w[i]) >> r
            im[j] = 0

        e = 0
        size = 2
        step = n >> 1
        while size <= n:
            m = 0
            for i in range(n):
                v = re[i]
                if v < 0:
                    v = -v
                if v > m:
                    m = v
                v = im[i]
                if v < 0:
                    v = -v
                if v > m:
                    m = v
            sh = 0
            if m >= 4096:
                sh = 1
                e += 1

            half = size >> 1
            for start in range(0, n, size):
                for k in range(half):
                    a = start + k
                    b = a + half
                    c = cs[k * step]
                    s = sn[k * step]
                    yr = re[b]
                    yi = im[b]
                    tr = (c * yr + s * yi) >> 14
                    ti = (c * yi - s * yr) >> 14
                    xr = re[a]
                    xi = im[a]
                    re[a] = (xr + tr) >> sh
                    im[a] = (xi + ti) >> sh
                    re[b] = (xr - tr) >> sh
                    im[b] = (xi - ti) >> sh
            size <<= 1
            step >>= 1
        return r + e