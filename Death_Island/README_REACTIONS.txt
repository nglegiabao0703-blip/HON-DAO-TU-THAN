DEATH ISLAND - Day 16.9 - Alex reactions
Requires already installed Combat Polish V3 and its existing sprite sheets.
No existing source or sprite files are included or replaced on extraction.
1. Close game and save all editor files. Extract into D:\Death_Island.
2. .\.venv\Scripts\python.exe test_alex_reactions.py
   H: simulated damage, R: heal, B: blocked hit, T: weapon, WASD: facing,
   SPACE: attack, SHIFT: dash, 1-4: skills, L: slow motion, ESC: exit.
3. .\.venv\Scripts\python.exe install_alex_reactions.py
4. .\.venv\Scripts\python.exe main.py
Rollback (close game first): .\.venv\Scripts\python.exe install_alex_reactions.py --rollback
Only player.py is patched. A timestamped backup is created. No gameplay values
are changed. Reactions use HP samples at Player.update and Player.draw, so
multiple events between samples may be observed as net HP changes. Death and
level-up are separate future states; heal requires existing heal_timer > 0.
Hurt is a rigid whole-sprite rotation/offset, not physical knockback. Heal
reuses intact V3 charge frames while idle, preserving armed variants.
Logic and patch/rollback tested locally; Pygame rendering not tested locally
because pygame is unavailable here. Installer runs sprite/render checks on PC.
