# Atmo – Ambient Mixer

**Atmo** is a desktop application that lets you mix ambient sounds to create your perfect atmosphere — rain + fireplace, forest + distant thunder, white noise + soft wind, café ambiance + keyboard typing, and more.

Built with Python + **CustomTkinter** + **pygame**.


## ✨ Features

- **Individual sound toggles** – turn sounds on/off with smooth fade
- **Per-sound volume sliders** – fine-tune each layer
- **Global master volume** + **master play/pause** control
- **Spacebar hotkey** → instantly play/stop everything
- **Persistent settings** – remembers last volumes, active sounds & master state (saved in `atmo.ini`)
- **Dark modern UI** with CustomTkinter
- **Cross-platform** (Windows, macOS, Linux — best tested on Windows)
- Auto-detects `.ogg`, `.wav`, `.mp3` files in the `sound/` folder
- Clean fade-out when stopping sounds (no hard cuts)

## Screenshots

![Main Interface](images/atmo1.png)

## Quick Start (Windows / macOS / Linux)

### 1. Prerequisites

- Python **3.9 – 3.12** recommended
- customtkinter
- pygame

### 2. Add your sounds
Create a folder called sound next to atmo.py (or wherever your script is) and put your audio files there. 

Supported formats: .ogg, .wav, .mp3

Example structure:
```bash
atmo/
├── atmo.py
├── sound/
│   ├── rain.ogg
│   ├── fireplace crackling.wav
│   ├── distant thunder.mp3
│   ├── forest birds morning.ogg
│   ├── white noise fan.mp3
│   └── ...
└── atmo.ini    (created automatically)
```
### 3.  Run the app

```bash
python atmo.py
# or on some systems:
python3 atmo.py
```
### Hotkeys
Space: Play / Stop all sounds

