# Linux Mint Monitor Manager

Automatically restores monitor configurations after display mode changes.

## Features

- Automatically detects monitor configuration changes.
- Selects the highest available resolution and refresh rate
  for the primary monitor.
- Keeps the secondary monitor at 1920x1080 @ 144Hz.
- Keeps the secondary monitor rotated left.
- Automatically positions the secondary monitor to the
  right of the primary display.
- Supports automatic startup through Cinnamon.
- No keyboard shortcuts required.

## Requirements

- Linux Mint Cinnamon
- X11 session
- Python 3
- xrandr
- AMD Radeon GPU (tested with RX 7900 XT)
- ASUS ROG Strix OLED XG32UCWMG (tested configuration)

## Installation

Clone the repository:

```bash
git clone https://github.com/MatthewBaggethun/LinuxDualModeMonitorManager.git
```

Enter the directory:

```bash
cd linux-mint-monitor-manager
```

Run the installer:

```bash
chmod +x install.sh
./install.sh
```

The python script should activate after installation and after startup. If not, log out and back in to activate automatic startup.

## Uninstallation

```bash
./uninstall.sh
```

## Configuration

The current implementation assumes:

- Primary display: DisplayPort-0
- Secondary display: DisplayPort-1
- Secondary resolution: 1920x1080
- Secondary refresh rate: 144Hz
- Secondary orientation: Left

## Manual Adjustments

The python script is hard-coded to work for my setup, but can be easily altered to suit other desktop environments. You have to be able to read and write python to get your specific functionality out of this utility. Any AI should be sufficient for your specific use-case.
