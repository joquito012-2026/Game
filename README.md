# Neon Arcade Games

A collection of Neon arcade games, including a Streamlit browser edition of Neon Block Arena.

## Browser app

The cloud-hosted app is defined in `app.py`. It uses a keyboard-and-mouse HTML canvas game and does not require Pygame in the browser.

Run locally:

```bash
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open Streamlit Community Cloud and create a new app.
3. Select the repository and branch.
4. Set the **Main file path** to `app.py`.
5. Deploy.

No additional secrets or environment variables are required.

## Desktop Pygame games

- `neon_block_arena.py` — move, aim with the mouse, shoot enemy blocks, and survive.
- `neon_dodge.py` — dodge incoming neon arrows.
- `dodge_survival.py` — original simple arrow-dodging game.

Run the desktop version:

```bash
python neon_block_arena.py
```

## Controls

- Move: WASD or arrow keys
- Aim: mouse
- Shoot: Space or left mouse button
- Restart after game over: R
- Quit: Escape

Requires Python 3.9+ and Pygame for the desktop editions.
