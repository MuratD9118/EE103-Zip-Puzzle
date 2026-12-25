# Zip Puzzle — Challenge Edition (EE 103 Bonus Project)

A 10-level Zip / Numberlink-style puzzle made with Python and Pygame. The game window is resizable and the board adapts to the available window height.

## Requirements
- Python 3.9+
- pygame-ce (the Community Edition; it uses `import pygame`)

## Install and run
Open a terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Controls
- Left-click or drag to extend the path to an adjacent cell.
- Move onto the immediately previous cell to undo the last step.
- Press `R` to restart the current level.
- After `SOLVED!` appears, press `SPACE` to go to the next level.

## Levels
There are 10 levels. Grid sizes progress from 3x3 to 7x7. Later levels use larger boards and fewer clues relative to the number of cells. Each puzzle is generated with a guaranteed complete path that visits every cell exactly once and reaches numbered clues in order.

## Logic tests
The game rules are separated from Pygame in `logic.py`.
Run the tests with:

```bash
python logic.py
```

The file contains at least three `assert` tests for each required function:
- `is_adjacent(a, b)`
- `can_move(path, cell, level)`
- `is_solved(path, level)`

## AI tool and example prompts
AI tool used: ChatGPT.

Example prompts:
1. "Help me plan a beginner-friendly Zip puzzle in Python using Pygame."
2. "Write plain Python functions is_adjacent, can_move and is_solved without importing Pygame."
3. "Make ten progressively harder levels with larger grids and explain the game logic."

## Before submission
Read and understand `is_adjacent`, `can_move`, and `is_solved`. The assignment requires you to explain the logic in your own words in a 2–3 minute screen recording. Run the game and test the controls before recording.
