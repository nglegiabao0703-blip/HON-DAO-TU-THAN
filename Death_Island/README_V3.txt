DEATH ISLAND - ALEX COMBAT POLISH V3 / DAY 16

Requirements: existing working Day 16.8 installation (Combat V2 + Alex Skills),
Python 3.11, Pygame already installed. No extra libraries or Codex needed.
Save all files and exit the game before installing. Extract into D:\Death_Island.

1. .\.venv\Scripts\python.exe test_alex_polish_v3.py
   WASD: direction; T: weapon; SPACE: attack; Shift: dash; 1-4: skill.
   L: slow motion; P: pause; N: next frame; ESC: exit.
2. .\.venv\Scripts\python.exe install_alex_polish_v3.py
   Checks assets and existing hooks, backs up player.py, changes one import.
   Does not modify main.py, animation.py, gameplay or older PNGs.
3. .\.venv\Scripts\python.exe main.py
4. If unhappy: .\.venv\Scripts\python.exe install_alex_polish_v3.py --rollback
   Restores the previous import only, preserving other later edits.

1096 frames across 11 transparent sheets (144x144 cells, character scale unchanged).
Art: manually specified 2D joint poses and eased interpolation, using original
Alex textures. Not a professionally redrawn frame-by-frame or 3D animation.
Skill visuals still start when the existing skill logic accepts activation;
existing gameplay timing, VFX and SFX are unchanged. This means impact/release
visual timing may not exactly match the existing immediate gameplay event.
Validation here: Python compilation, Pillow pixel bounds on every frame,
prior player patch chain and rollback, simulated Pygame surface/state test.
Real Pygame preview, camera, FPS and gameplay require verification on your PC.
