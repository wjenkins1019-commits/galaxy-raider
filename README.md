# Galaxy Raider

An Asteroids-style space shooter for Mac (and Windows), written in Python with Pygame.
The ships and rocks were rendered in Blender and are packed inside `galaxy_raider.py`.

## Install on a Mac

1. Download this repo (green **Code** button → **Download ZIP**) and unzip it.
2. Right-click **Install Galaxy Raider.command** → **Open**, then **Open** again.
3. When it says Done, double-click **Galaxy Raider** on your Desktop.

The installer needs Python 3 and the internet once. To run it straight from the code instead:

```
pip install pygame numpy
python3 galaxy_raider.py
```

## Features

- 1 player, 2-player co-op, or split-screen co-op, with keyboard or Xbox controllers
- **Three ships to unlock:** Raider (all-rounder), Striker (light fighter, unlocks at level 4)
  and Titan (battleship, unlocks at level 7). Unlocked ships stay unlocked.
- **Hangar between levels:** spend credits from smashed rocks on Engines, Guns, Armor and Missile Rack
- **Power-up bank:** save shields, triple shot, rapid fire, nova blasts and wingmen to use later
- Homing missiles, hyperspace, and a mothership every 3rd level

## Controls

| | Keyboard (1 player) | Xbox controller |
|---|---|---|
| Steer / thrust | Arrows or WASD | Left stick, LT forward, RT reverse |
| Fire | Space | A |
| Missile | E or M | X or RB |
| Hyperspace | Shift | B |
| Use saved power-up | R | Y |
| Switch saved power-up | Q | LB |
| Pause | P | Menu |

In 2-player keyboard mode, player 1 uses WASD / Space / E / Left Shift / R / Q and
player 2 uses the arrows / Enter / M / Right Shift / L / K. F11 or F toggles fullscreen.
