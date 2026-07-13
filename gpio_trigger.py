"""
GPIO Button Trigger for Kiosk Interface
========================================
Listens for a hardware button press on GPIO 17 (Pin 11) and simulates
a spacebar keypress via xdotool so the React app enters "listening" mode.

Wiring:
  - One leg of the button → GPIO 17 (Pin 11)
  - Other leg of the button → GND (Pin 9 or any GND)

Prerequisites:
  sudo apt install xdotool
  pip install gpiozero

Usage:
  python gpio_trigger.py
"""

import subprocess
import sys

try:
    from gpiozero import Button
except ImportError:
    print("ERROR: gpiozero is not installed. Install with: pip install gpiozero")
    sys.exit(1)

GPIO_PIN = 17
BOUNCE_TIME = 0.3  # seconds — debounce to prevent double-triggers


def on_button_pressed():
    """Simulate a spacebar keypress so the browser toggles listening mode."""
    print("Button pressed — sending spacebar keypress")
    try:
        subprocess.run(
            ["xdotool", "key", "space"],
            check=True,
            timeout=2,
        )
    except FileNotFoundError:
        print("ERROR: xdotool not found. Install with: sudo apt install xdotool")
    except subprocess.TimeoutExpired:
        print("WARNING: xdotool timed out")
    except subprocess.CalledProcessError as e:
        print(f"WARNING: xdotool failed with exit code {e.returncode}")


def main():
    button = Button(GPIO_PIN, pull_up=True, bounce_time=BOUNCE_TIME)
    button.when_pressed = on_button_pressed

    print(f"GPIO trigger active on pin {GPIO_PIN}")
    print("Press the hardware button to simulate spacebar...")
    print("Press Ctrl+C to exit.\n")

    try:
        from signal import pause
        pause()
    except KeyboardInterrupt:
        print("\nGPIO trigger stopped.")


if __name__ == "__main__":
    main()
