# Dinosaur Runner

A simple endless runner game built with Python and Pygame, inspired by the Chrome Dino game.

## Features

- Jump over cactus obstacles and earn points.
- Increasing difficulty every five points.
- Session high score and restart screen.
- Scrolling ground and collision detection.
- Optional custom images, sounds and font; built-in graphics work without assets.

## Installation and launch

Requires Python 3 and Pygame. Open a terminal in the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

## Controls

- Space or Up Arrow: start, jump or restart.
- Escape: exit.

## Project structure

- `main.py` — game logic and classes.
- `assets/` — optional custom assets.
- `requirements.txt` — dependencies.

See `assets/README.md` for supported asset filenames. Original synthesized arcade-style background music and sound effects are included. The original images and font are not included. Only add assets you have permission to distribute. High scores reset when the application closes.
