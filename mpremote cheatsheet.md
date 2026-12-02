# `mpremote` Cheatsheet for Raspberry Pi Pico (MicroPython)

> **Path convention:** In `mpremote` filesystem commands, a leading
> colon `:` refers to the Pico's flash filesystem (for example,
> `:main.py` or `:/lib`), while unprefixed paths refer to your host
> computer. When chaining a multi-argument command (like `cp` or `rm`)
> with another command, terminate the argument list with `+`.

---

## Connection & REPL

| Command                           | What it does                                                    |
|:----------------------------------|:----------------------------------------------------------------|
| `mpremote`                        | Auto-connects to the first available board and opens the REPL.  |
| `mpremote devs`                   | Lists connected serial devices and their IDs/ports.             |
| `mpremote a0` / `mpremote c3`     | Shortcuts for `/dev/ttyACM0` (Linux/macOS) or `COM3` (Windows). |
| `mpremote connect id:<ID>`        | Connects to a specific Pico by USB serial ID.                   |
| `mpremote repl --capture log.txt` | Opens REPL and saves session output to `log.txt`.               |

### Interactive REPL Shortcuts
* `Ctrl + C` — Interrupt a running loop (`KeyboardInterrupt`).
* `Ctrl + D` — Soft reboot the MicroPython interpreter.
* `Ctrl + E` — Enter paste mode (`Ctrl + D` to execute, `Ctrl + C` to
  cancel).
* `Ctrl + ]` (or `Ctrl + X`) — Exit `mpremote` back to your host
  shell.

---

## Files on the Pico (`:` = Pico flash)

| Command                         | What it does                                                   |
|:--------------------------------|:---------------------------------------------------------------|
| `mpremote ls`                   | Lists files in the Pico's current/root directory.              |
| `mpremote tree`                 | Prints a directory tree of files on the Pico.                  |
| `mpremote cat :main.py`         | Prints the contents of `:main.py`.                             |
| `mpremote cp blink.py :main.py` | Copies local `blink.py` to the Pico as `main.py`.              |
| `mpremote cp -r lib/ :lib/`     | Recursively copies a local `lib/` folder to `:lib/`.           |
| `mpremote cp :boot.py .`        | Downloads `:boot.py` from the Pico to the current host folder. |
| `mpremote mkdir :data`          | Creates a `:data` directory on the Pico.                       |
| `mpremote rm :old.py`           | Deletes `:old.py` from the Pico (`rm -r :dir` for folders).    |
| `mpremote sha256sum :main.py`   | Prints SHA-256 hash of a file on the Pico.                     |

---

## Running Code, Live Mounts & Packages

| Command | What it does |
| :--- | :--- |
| `mpremote run test_sensor.py` | Runs a local script on the Pico without saving it to flash. |
| `mpremote exec "import machine; print(machine.freq())"` | Runs a one-liner or snippet and prints output. |
| `mpremote eval "1 + 1"` | Evaluates a Python expression and prints the result. |
| `mpremote mount .` | Mounts your current host folder at `/remote` on the Pico and opens REPL. |
| `mpremote mount . exec "import my_module"` | Tests a local module over the mount without copying files first. |
| `mpremote mip install <package>` | Installs a MicroPython package onto the Pico (requires network/host setup). |

---

## Reset, Bootloader & Clock

| Command               | What it does                                                                                     |
|:----------------------|:-------------------------------------------------------------------------------------------------|
| `mpremote reset`      | Resets the Pico.                                                                                 |
| `mpremote bootloader` | Reboots the Pico into USB mass-storage bootloader (`RPI-RP2`) mode for flashing `.uf2` firmware. |
| `mpremote rtc --set`  | Syncs the Pico's RTC to your host computer's current time.                                       |
| `mpremote rtc`        | Reads the current datetime tuple from the Pico's RTC.                                            |

---

## Handy Chained Workflows

* **Upload, soft-reset, and watch REPL:**
  ```bash
  mpremote cp main.py :main.py + soft-reset repl
  ```
* **Live edit loop with quick re-run key:** ```bash mpremote mount
  . repl --inject-code "import app" ``` *(Press `Ctrl + D` to
  soft-reset state while keeping the mount, then `Ctrl + J` to run
  `import app`.)*
* **Start a background script and drop into REPL:** ```bash mpremote
  run --no-follow worker.py repl ```
