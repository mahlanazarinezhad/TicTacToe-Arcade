# 🎮 Tic Tac Toe Arcade

A desktop Tic-Tac-Toe game developed with **Python** and **Pygame CE**, featuring an AI opponent powered by the Minimax algorithm, local multiplayer, match history, player statistics, and an interactive graphical interface.

## ✨ Features

- **Single-Player Mode:** Play against an AI opponent.
- **Two-Player Mode:** Play locally with another player.
- **Three Difficulty Levels:** Easy, Medium, and Hard.
- **Minimax AI:** Intelligent move selection using the Minimax algorithm.
- **Suggested Move:** Press `H` during a game to highlight a recommended move.
- **Undo:** Undo previous moves.
- **Game History:** Review previous matches and player results.
- **Player Statistics:** Track wins, losses, and draws.
- **Sound Effects:** Audio feedback and background music.
- **Player Customization:** Select player symbols (X or O) and starting player.
- **Resizable Interface:** Adapt the game window to different sizes.
- **Automatic Saving:** Save settings and match history using JSON.

## 🛠️ Technologies

- Python 3
- Pygame CE
- JSON
- Minimax Algorithm
- PyInstaller

## 📋 Requirements

- Python 3
- Pygame CE
- PyInstaller (required only for building the Windows executable)

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/mahlanazarinezhad/TicTacToe-Arcade.git
cd TicTacToe-Arcade
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## ▶️ Run the Game

Start the application using:

```bash
python main.py
```

Alternatively, on Windows, run:

```text
run_game.bat
```

## 🎯 Game Controls

| Key | Action |
|---|---|
| H | Suggest a recommended move |
| U | Undo the previous move |
| R | Start a new game |
| ESC | Return to the menu |

The suggested move is highlighted on the game board with a green outline.

## 🧠 AI Algorithm

The game uses the **Minimax algorithm** to evaluate possible game states and determine optimal moves.

The AI supports three difficulty levels:

- **Easy:** Selects random legal moves.
- **Medium:** Combines optimal Minimax moves with random moves.
- **Hard:** Selects the best available move using Minimax.

The suggested-move feature also uses the Minimax algorithm to recommend a move for the current player.

## 🏗️ Build Windows Executable

To generate a Windows executable, run:

```text
build_windows.bat
```

The executable will be generated in:

```text
dist/TicTacToe/TicTacToe.exe
```

PyInstaller is used to package the application.

## 📁 Project Structure

```text
TicTacToe-Arcade/
│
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

## 📦 Windows Release

A packaged Windows version is available in the GitHub Releases section.

**Version:** v1.0.0

[Download / View Windows Release](https://github.com/mahlanazarinezhad/TicTacToe-Arcade/releases/tag/v1.0.0)

## 🎓 Educational Purpose

This project was developed as an educational exercise in Python programming, artificial intelligence, game development, algorithm design, and graphical user interface development.

It demonstrates the practical application of the Minimax algorithm in a classic strategy game.

## 👩‍💻 Repository

**GitHub:** [TicTacToe-Arcade](https://github.com/mahlanazarinezhad/TicTacToe-Arcade)

