# Neon Arcade Games

A small collection of Pygame arcade games.

## Included games

- `neon_block_arena.py` — latest version: move, aim with the mouse, shoot enemy blocks, and survive.
- `neon_dodge.py` — dodge incoming neon arrows.
- `dodge_survival.py` — original simple arrow-dodging game.

## Open in Visual Studio Code

1. Extract the ZIP file.
2. Open VS Code.
3. Choose **File → Open Folder...** and select the extracted `neon_arcade_project` folder.
4. Open the integrated terminal (**Terminal → New Terminal**).
5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Run the latest game:

   ```bash
   python neon_block_arena.py
   ```

You can also run either earlier game with:

```bash
python neon_dodge.py
python dodge_survival.py
```

## Controls — Neon Block Arena

- Move: WASD or arrow keys
- Aim: mouse
- Shoot: Space or left mouse button
- Restart after game over: R
- Quit: Escape

Requires Python 3.9+ and Pygame.
