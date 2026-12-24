# Tic Tac Toe Arcade

A desktop Tic-Tac-Toe game developed with Python and Pygame CE.

## Features

- Single-player mode against AI
- Local two-player mode
- Three difficulty levels: Easy, Medium, and Hard
- AI opponent powered by the Minimax algorithm
- Undo and New Game options
- Game history and player statistics
- Sound effects and background music
- Player symbol selection (X or O)
- Starting player selection
- Resizable graphical interface
- Automatic saving of settings and match history

## Technologies

- Python
- Pygame CE
- JSON
- PyInstaller

## Requirements

- Python 3
- pygame-ce
- pyinstaller (for building the executable)

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd TicTacTeo-AI
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Game

```bash
python main.py
```

## Build Windows Executable

Run the following script:

```text
build_windows.bat
```

The executable will be generated in:

```text
dist/TicTacToe/TicTacToe.exe
```

## AI Algorithm

The game uses the Minimax algorithm to evaluate possible game states and select moves.

- **Easy:** Random legal moves.
- **Medium:** Combines optimal Minimax moves with random moves.
- **Hard:** Selects the best move using Minimax.

## Project Structure

```text
TicTacTeo-AI/
├── main.py
├── ai.py
├── game_logic.py
├── test-ai.py
├── requirements.txt
├── build_windows.bat
├── run_game.bat
├── README.md
└── .gitignore
```

## Educational Purpose

This project was developed as an educational exercise in Python programming, game logic, artificial intelligence, and graphical user interface development.
