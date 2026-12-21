DEATH ISLAND - DAY 16.12
Extract into D:\Death_Island. No extra dependencies, no Codex.
Save all files and close game first. In PowerShell:
1. .\.venv\Scripts\python.exe measure_day16_fps.py before
   Same level, play 30-60s keyboard and 30-60s camera, optional scan. Exit normally.
2. .\.venv\Scripts\python.exe install_alex_performance.py
3. .\.venv\Scripts\python.exe test_alex_performance.py
4. .\.venv\Scripts\python.exe check_alex_integration.py
5. .\.venv\Scripts\python.exe measure_day16_fps.py after
   Repeat identical scenarios. Exit normally.
6. .\.venv\Scripts\python.exe measure_day16_fps.py compare
   Reports fps_day16_before.json and fps_day16_after.json.
Normal launch remains main.py.
Rollback: .\.venv\Scripts\python.exe install_alex_performance.py --rollback
Only animation.py and alex_polish_v3.py are patched. Timestamped backups.
Frames shared read-only; per-instance playback state and lists independent.
Cache limit 112 MiB counts cached pixel bytes, not total process memory.
Actual 96px Player uses roughly 95 MiB of scaled frame pixels; cache prevents duplicate loads on restart, not all RAM usage. Old V2 combat PNGs remain on disk for compatibility with earlier tests/rollback.
No camera, FPS cap, model, gameplay or combat timing changes. This targets initialization and replay stutter, not a guaranteed steady-state FPS increase. FPS measurement is optional and measures display.flip intervals, not camera inference rate; other screens excluded, first 2s after mode changes skipped. Each mode stores up to 18000 recent intervals. Use same gameplay and camera conditions. Do not compare if reports have insufficient data.
Tested here: exact patch/reversal, mock LRU and FPS math, syntax. Pygame runtime checks must run locally.
