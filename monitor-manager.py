#!/usr/bin/env python3

import re
import subprocess
import time
from datetime import datetime

ASUS = "DisplayPort-0"
SECOND = "DisplayPort-1"

SECOND_MODE = (1920, 1080)
SECOND_RATE = 144.0
POLL_INTERVAL = 1.0

def get_displays():
    result = subprocess.run(
        ["xrandr", "--query"],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        return None

    displays = {}
    current = None

    for line in result.stdout.splitlines():
        header = re.match(
            r'^(\S+) connected( primary)?'
            r'(?: (\d+)x(\d+)\+(-?\d+)\+(-?\d+))?(?: (.*))?$',
            line
        )

        if header:
            name = header.group(1)
            tail = header.group(7) or ""
            rotation_text = tail.split("(")[0]

            rotation = "normal"
            for direction in ("left", "right", "inverted"):
                if re.search(r'\b' + direction + r'\b', rotation_text):
                    rotation = direction
                    break

            displays[name] = {
                "primary": bool(header.group(2)),
                "width": int(header.group(3)) if header.group(3) else None,
                "height": int(header.group(4)) if header.group(4) else None,
                "x": int(header.group(5)) if header.group(5) else None,
                "y": int(header.group(6)) if header.group(6) else None,
                "rotation": rotation,
                "modes": []
            }
            current = name
            continue

        mode = re.match(r'^\s+(\d+)x(\d+)\s+(.*)$', line)

        if mode and current:
            width, height = int(mode.group(1)), int(mode.group(2))
            rates = re.findall(
                r'(\d+(?:\.\d+)?)([*+]*)',
                mode.group(3)
            )

            for rate, flags in rates:
                displays[current]["modes"].append({
                    "width": width,
                    "height": height,
                    "rate": float(rate),
                    "current": "*" in flags
                })

    return displays


def best_asus_mode(display):
    modes = display["modes"]
    if not modes:
        return None

    largest = max(m["width"] * m["height"] for m in modes)

    candidates = [
        m for m in modes
        if m["width"] * m["height"] == largest
    ]

    return max(candidates, key=lambda m: m["rate"])


def current_mode(display):
    return next(
        (m for m in display["modes"] if m["current"]),
        None
    )


def close_rate(a, b):
    return a is not None and abs(a - b) < 0.1


def configure():
    displays = get_displays()

    if not displays or ASUS not in displays or SECOND not in displays:
        return

    a = displays[ASUS]
    b = displays[SECOND]

    if a["width"] is None or b["width"] is None:
        return

    best = best_asus_mode(a)
    second = current_mode(b)
    active_asus = current_mode(a)

    if not best or not second or not active_asus:
        return

    width = best["width"]
    height = best["height"]
    rate = best["rate"]
    vertical_offset = vertical_offset = (height - 1920) // 2

    correct = (
        a["primary"]
        and a["x"] == 0 and a["y"] == 0
        and a["rotation"] == "normal"
        and (a["width"], a["height"]) == (width, height)
        and close_rate(active_asus["rate"], rate)
        and (second["width"], second["height"]) == SECOND_MODE
        and close_rate(second["rate"], SECOND_RATE)
        and b["rotation"] == "left"
        and b["x"] == width and b["y"] == vertical_offset
    )

    if correct:
        return

    command = [
        "xrandr",
        "--output", ASUS,
        "--mode", f"{width}x{height}",
        "--rate", str(rate),
        "--pos", "0x0",
        "--rotate", "normal",
        "--primary",
        "--output", SECOND,
        "--mode", f"{SECOND_MODE[0]}x{SECOND_MODE[1]}",
        "--rate", str(SECOND_RATE),
        "--rotate", "left",
        "--pos", f"{width}x{vertical_offset}"
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode == 0:
        print(
            f"[{datetime.now():%H:%M:%S}] "
            f"Applied ASUS {width}x{height}@{rate}Hz; "
            f"secondary monitor fixed at 1080x1920@144Hz.",
            flush=True
        )
    else:
        print(f"xrandr error: {result.stderr}", flush=True)


print("Monitor manager started.", flush=True)

previous = None
stable_count = 0

while True:
    try:
        result = subprocess.run(
            ["xrandr", "--query"],
            capture_output=True, text=True
        )

        if result.returncode == 0:
            snapshot = result.stdout

            if snapshot == previous:
                stable_count += 1
            else:
                previous = snapshot
                stable_count = 0

            # Wait for the display configuration to settle.
            if stable_count >= 2:
                configure()

        else:
            previous = None
            stable_count = 0

    except Exception as error:
        print(f"Monitor manager error: {error}", flush=True)

    time.sleep(POLL_INTERVAL)
