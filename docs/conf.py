import os
import sys
import types
import builtins

sys.path.insert(0, os.path.abspath("../src"))

# MicroPython-only names, replaced so the modules can be imported on a PC
micropython = types.ModuleType("micropython")
micropython.const = lambda x: x
micropython.native = micropython.viper = lambda f: f
sys.modules["micropython"] = micropython
builtins.ptr16 = builtins.ptr32 = int

project = "DE2 Audio Spectrum Analyzer"
author = "Jan Pánik, Matěj Berger, Daniel Kubica"
extensions = ["sphinx.ext.autodoc"]
autodoc_mock_imports = ["machine", "neopixel", "framebuf", "ustruct", "utime"]
html_theme = "alabaster"