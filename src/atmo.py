import customtkinter as ctk
import pygame
from pathlib import Path
import configparser
import platform
import os
import sys
from typing import Dict


class AtmoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Atmo - Ambient Sound Mixer")
        self.geometry("900x600")
        #self.iconbitmap("./atmo.ico")

        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            self.base_dir = Path(sys.executable).parent.resolve()
        else:
            self.base_dir = Path(__file__).parent.resolve()

       #self.iconbitmap(resource_path("atmo.ico"))

        self.sound_dir = self.base_dir / "sound"
        self.settings_file = self.base_dir / "atmo.ini"

        # Optional debug prints (comment out or remove after testing)
        print(f"Base directory: {self.base_dir}")
        print(f"Sound directory: {self.sound_dir}")
        if self.sound_dir.exists():
            found_files = list(self.sound_dir.glob("*"))
            print(f"Found {len(found_files)} files in sound/:")
            for f in found_files:
                print(f"  - {f.name}")
        else:
            print("WARNING: sound/ folder not found at expected location!")

        # Windows audio compatibility
        if platform.system() == "Windows":
            os.environ["SDL_AUDIODRIVER"] = "directsound"

        # Pygame mixer init
        pygame.mixer.pre_init(44100, -16, 2, 2048)
        pygame.mixer.init()

        # Data containers
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.volumes: Dict[str, float] = {}
        self.active_channels: Dict[str, pygame.mixer.Channel] = {}
        self.switches_var: Dict[str, ctk.BooleanVar] = {}
        self.sliders: Dict[str, ctk.CTkSlider] = {}

        # Startup restore values
        self.active_on_startup: set[str] = set()
        self.master_vol_on_startup: int = 85
        self.master_play_on_startup: bool = False

        # Master controls
        self.master_play_var = ctk.BooleanVar(value=False)

        # Load data
        self.load_settings()
        self.load_sounds()

        # Ensure all sounds have a volume entry
        for key_lower in self.sounds:
            if key_lower not in self.volumes:
                self.volumes[key_lower] = 0.35

        # Build GUI
        self.build_gui()

        # Restore saved state
        self.restore_state()

        # Status bar
        status_text = f"{len(self.sounds)} ambient sounds loaded"
        ctk.CTkLabel(self, text=status_text, font=("Segoe UI", 12)).pack(pady=12)

        # Cleanup on close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def load_settings(self):
        config = configparser.ConfigParser()

        # Reset defaults
        self.volumes = {}
        self.active_on_startup = set()
        self.master_vol_on_startup = 85
        self.master_play_on_startup = False

        if self.settings_file.exists():
            try:
                config.read(self.settings_file)

                # Volumes
                if "Volumes" in config:
                    for key, value in config["Volumes"].items():
                        key_lower = key.lower().strip()
                        try:
                            self.volumes[key_lower] = float(value)
                            print(f"Loaded volume: {key_lower} = {float(value):.2f}")
                        except ValueError:
                            pass

                # Active sounds
                if "Active" in config and "sounds" in config["Active"]:
                    active_str = config["Active"]["sounds"].strip()
                    if active_str:
                        self.active_on_startup = {
                            s.strip().replace("-", " ").replace("_", " ").title()
                            for s in active_str.split(",")
                            if s.strip()
                        }

                # Master settings
                if "Master" in config:
                    if "volume" in config["Master"]:
                        try:
                            self.master_vol_on_startup = int(config["Master"]["volume"])
                        except ValueError:
                            pass
                    if "play" in config["Master"]:
                        self.master_play_on_startup = config["Master"].getboolean("play", False)

            except Exception as e:
                print(f"Error reading atmo.ini: {e}")

    def save_settings(self):
        config = configparser.ConfigParser()

        # Volumes
        config["Volumes"] = {k: f"{v:.3f}" for k, v in self.volumes.items()}

        # Active sounds 
        active_now_lower = [k for k, var in self.switches_var.items() if var.get()]
        config["Active"] = {"sounds": ", ".join(active_now_lower) if active_now_lower else ""}

        # Master
        config["Master"] = {
            "volume": str(int(self.master_vol_slider.get())),
            "play": str(self.master_play_var.get()).lower()
        }

        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                config.write(f)
            print("Settings saved successfully")
        except Exception as e:
            print(f"Error saving atmo.ini: {e}")

    def load_sounds(self):
        extensions = ("*.ogg", "*.wav", "*.mp3")
        for pattern in extensions:
            for file in self.sound_dir.glob(pattern):
                key_lower = file.stem.replace("-", " ").replace("_", " ").lower().strip()
                display_name = key_lower.title()

                if key_lower in self.sounds:
                    continue

                try:
                    snd = pygame.mixer.Sound(str(file))
                    self.sounds[key_lower] = snd

                    vol = self.volumes.get(key_lower, 0.35)
                    snd.set_volume(0.0)  # Start silent to avoid pops on first play

                except Exception as e:
                    print(f"Failed to load {file.name}: {e}")

    def set_sound_active(self, key_lower: str, active: bool):
        if key_lower not in self.sounds:
            return

        snd = self.sounds[key_lower]

        if active and self.master_play_var.get():
            if key_lower not in self.active_channels or not self.active_channels[key_lower].get_busy():
                ch = snd.play(loops=-1)
                if ch:
                    self.active_channels[key_lower] = ch
                    master_factor = self.master_vol_slider.get() / 100
                    snd.set_volume(self.volumes.get(key_lower, 0.35) * master_factor)
        else:
            if key_lower in self.active_channels:
                self.active_channels[key_lower].fadeout(500)
                del self.active_channels[key_lower]

    def update_individual_volume(self, key_lower: str, value: float):
        vol = value / 100
        self.volumes[key_lower] = vol
        if key_lower in self.active_channels and self.active_channels[key_lower].get_busy():
            master_factor = self.master_vol_slider.get() / 100
            self.sounds[key_lower].set_volume(vol * master_factor)

    def update_master_volume(self, value: float):
        factor = value / 100
        for key_lower, snd in self.sounds.items():
            if key_lower in self.active_channels and self.active_channels[key_lower].get_busy():
                snd.set_volume(self.volumes.get(key_lower, 0.35) * factor)

    def on_master_toggle(self):
        if self.master_play_var.get():
            for key_lower, var in self.switches_var.items():
                if var.get():
                    self.set_sound_active(key_lower, True)
        else:
            for key_lower in list(self.active_channels.keys()):
                if key_lower in self.active_channels:
                    self.active_channels[key_lower].fadeout(600)
                    del self.active_channels[key_lower]

    def toggle_master_with_space(self, event=None):
        self.master_play_var.set(not self.master_play_var.get())
        self.on_master_toggle()

    def build_gui(self):
        # Header with master play/pause
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 10))

        ctk.CTkSwitch(
            header,
            text="Play/Stop",
            variable=self.master_play_var,
            command=self.on_master_toggle,
            font=("Segoe UI", 14),
            switch_width=54,
            switch_height=28
        ).pack(side="right", padx=10)

        # Master volume
        master_frame = ctk.CTkFrame(self, fg_color="transparent")
        master_frame.pack(fill="x", padx=30, pady=8)

        ctk.CTkLabel(master_frame, text="Master Volume", width=140, anchor="w").pack(side="left")
        self.master_vol_slider = ctk.CTkSlider(
            master_frame,
            from_=0,
            to=100,
            command=self.update_master_volume,
            button_color="#1f6aa5",
            button_hover_color="#144870"
        )
        self.master_vol_slider.pack(side="left", fill="x", expand=True, padx=12)

        # Spacebar hotkey
        self.bind("<space>", self.toggle_master_with_space)

        # Scrollable sound list
        scroll_frame = ctk.CTkScrollableFrame(self, corner_radius=0)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        for key_lower in sorted(self.sounds.keys()):
            display_name = key_lower.title()

            row = ctk.CTkFrame(scroll_frame, corner_radius=8)
            row.pack(fill="x", pady=6, padx=10)

            var = ctk.BooleanVar(value=False)
            self.switches_var[key_lower] = var

            ctk.CTkSwitch(
                row,
                text=display_name,
                variable=var,
                command=lambda k=key_lower: self.set_sound_active(k, self.switches_var[k].get()),
                font=("Segoe UI", 14)
            ).pack(side="left", padx=(12, 20), pady=12)

            slider = ctk.CTkSlider(
                row,
                from_=0,
                to=100,
                command=lambda v, k=key_lower: self.update_individual_volume(k, v),
                width=240
            )
            slider.set(int(self.volumes.get(key_lower, 0.35) * 100))
            slider.pack(side="left", fill="x", expand=True, padx=10, pady=12)
            self.sliders[key_lower] = slider

    def restore_state(self):
        self.master_vol_slider.set(self.master_vol_on_startup)
        self.master_play_var.set(self.master_play_on_startup)

        for key_lower in sorted(self.sounds.keys()):
            display_name = key_lower.title()
            if key_lower in self.switches_var:
                was_active = display_name in self.active_on_startup
                self.switches_var[key_lower].set(was_active)
                if was_active and self.master_play_on_startup:
                    self.set_sound_active(key_lower, True)

    def on_closing(self):
        for ch in list(self.active_channels.values()):
            if ch and ch.get_busy():
                ch.stop()
        pygame.mixer.quit()
        self.save_settings()
        self.destroy()

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    app = AtmoApp()
    app.mainloop()