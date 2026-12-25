import pygame
import random
import json
import math
import struct
from pathlib import Path
from datetime import datetime

# =====================================================
# TIC TAC TOE ARCADE
# Install: pip install pygame-ce
# Run:     python main.py
# =====================================================

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

WIDTH, HEIGHT = 1000, 760
MIN_WIDTH, MIN_HEIGHT = 760, 720
FPS = 60

BG = (10, 13, 27)
PANEL = (22, 27, 49)
PANEL2 = (31, 39, 67)
BORDER = (57, 70, 105)
WHITE = (244, 247, 255)
MUTED = (151, 165, 195)
CYAN = (73, 230, 238)
PINK = (255, 105, 174)
PURPLE = (167, 130, 255)
GREEN = (91, 231, 165)
YELLOW = (255, 213, 112)
RED = (255, 112, 125)

DATA_DIR = Path.home() / ".tic_tac_toe_arcade"
DATA_DIR.mkdir(exist_ok=True)
SETTINGS_FILE = DATA_DIR / "settings.json"
HISTORY_FILE = DATA_DIR / "history.json"

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6)
]


def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
    except Exception:
        pass
    return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
    except Exception as error:
        print("Save error:", error)


# -------------------- SOUND GENERATION --------------------

def make_tone(frequency=440, duration=0.12, volume=0.2):
    try:
        sample_rate = 22050
        count = int(sample_rate * duration)
        raw = bytearray()
        for i in range(count):
            t = i / sample_rate
            fade = min(1.0, i / 180, (count - i) / 500)
            value = math.sin(2 * math.pi * frequency * t)
            sample = int(32767 * volume * fade * value)
            raw.extend(struct.pack("<h", sample))
        return pygame.mixer.Sound(buffer=bytes(raw))
    except Exception as error:
        print("Sound generation error:", error)
        return None


def make_ambient():
    try:
        sample_rate = 22050
        duration = 8
        raw = bytearray()
        notes = [(110.00, 0.22), (164.81, 0.16), (220.00, 0.12), (329.63, 0.07)]
        for i in range(sample_rate * duration):
            t = i / sample_rate
            fade_in = min(1.0, t / 1.2)
            fade_out = min(1.0, (duration - t) / 1.2)
            fade = max(0.0, min(fade_in, fade_out))
            value = 0.0
            for frequency, amplitude in notes:
                value += math.sin(2 * math.pi * frequency * t) * amplitude
            modulation = 0.85 + 0.15 * math.sin(2 * math.pi * 0.18 * t)
            sample = int(32767 * 0.12 * fade * modulation * value)
            sample = max(-32768, min(32767, sample))
            raw.extend(struct.pack("<h", sample))
        return pygame.mixer.Sound(buffer=bytes(raw))
    except Exception as error:
        print("Music generation error:", error)
        return None


# -------------------- GAME LOGIC --------------------

def get_winner(board):
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(board):
        return "DRAW"
    return None


def minimax(board, ai, human, maximizing, depth=0):
    result = get_winner(board)
    if result == ai:
        return 10 - depth
    if result == human:
        return depth - 10
    if result == "DRAW":
        return 0
    if maximizing:
        best = -999
        for i in range(9):
            if board[i] is None:
                board[i] = ai
                score = minimax(board, ai, human, False, depth + 1)
                board[i] = None
                best = max(best, score)
        return best
    best = 999
    for i in range(9):
        if board[i] is None:
            board[i] = human
            score = minimax(board, ai, human, True, depth + 1)
            board[i] = None
            best = min(best, score)
    return best


def best_ai_move(board, ai, human):
    moves = [i for i in range(9) if board[i] is None]
    if not moves:
        return None
    best_score = -999
    best_moves = []
    for move in moves:
        board[move] = ai
        score = minimax(board, ai, human, False)
        board[move] = None
        if score > best_score:
            best_score = score
            best_moves = [move]
        elif score == best_score:
            best_moves.append(move)
    return random.choice(best_moves)


# -------------------- APPLICATION --------------------

class TicTacToeApp:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Tic Tac Toe Arcade")
        self.clock = pygame.time.Clock()
        self.running = True

        self.font = pygame.font.SysFont("segoeui", 20)
        self.small = pygame.font.SysFont("segoeui", 15)
        self.medium = pygame.font.SysFont("segoeui", 27, bold=True)
        self.large = pygame.font.SysFont("segoeui", 43, bold=True)
        self.symbol_font = pygame.font.SysFont("segoeui", 90, bold=True)

        self.background_cache = None
        self.background_cache_size = None

        # Resize events are debounced and applied once after dragging pauses.
        self.pending_resize = None
        self.resize_event_time = 0

        settings = load_json(SETTINGS_FILE, {})
        self.mode = settings.get("mode", "AI")
        if self.mode not in ("AI", "2P"):
            self.mode = "AI"
        self.difficulty = settings.get("difficulty", "Medium")
        if self.difficulty not in ("Easy", "Medium", "Hard"):
            self.difficulty = "Medium"
        self.human_symbol = settings.get("symbol", "X")
        if self.human_symbol not in ("X", "O"):
            self.human_symbol = "X"

        # X/O is the first player in both modes.
        self.starting_symbol = settings.get("starting_symbol", "X")
        if self.starting_symbol not in ("X", "O"):
            self.starting_symbol = "X"

        self.player1_name = settings.get("player1", "Player 1")
        self.player2_name = settings.get("player2", "Player 2")
        self.music_on = settings.get("music", True)
        self.effects_on = settings.get("effects", True)

        self.history = load_json(HISTORY_FILE, [])
        if not isinstance(self.history, list):
            self.history = []

        self.page = "menu"
        self.name_focus = None
        self.board = [None] * 9
        self.move_stack = []
        self.current_turn = "X"
        self.game_over = False
        self.winner = None
        self.winning_line = None
        self.last_move = None
        self.suggested_move = None
        self.ai_due = 0
        self.history_scroll = 0

        self.sounds = {
            "x": make_tone(520, 0.11, 0.25),
            "o": make_tone(370, 0.11, 0.25),
            "click": make_tone(720, 0.045, 0.12),
            "win": make_tone(660, 0.35, 0.25),
            "draw": make_tone(300, 0.25, 0.18),
            "lose": make_tone(190, 0.35, 0.22),
        }
        self.ambient = make_ambient()
        self.music_channel = None
        try:
            pygame.mixer.set_num_channels(8)
            self.music_channel = pygame.mixer.Channel(7)
        except Exception as error:
            print("Audio channel setup error:", error)
        self.start_music()
        self.save_settings()

    # -------------------- SETTINGS --------------------

    def save_settings(self):
        save_json(SETTINGS_FILE, {
            "mode": self.mode,
            "difficulty": self.difficulty,
            "symbol": self.human_symbol,
            "starting_symbol": self.starting_symbol,
            "player1": self.player1_name,
            "player2": self.player2_name,
            "music": self.music_on,
            "effects": self.effects_on
        })

    # -------------------- AUDIO --------------------

    def start_music(self):
        if not self.music_on or self.ambient is None:
            return
        try:
            if pygame.mixer.get_init() is None:
                return
            if self.music_channel is None:
                self.music_channel = pygame.mixer.Channel(7)
            if not self.music_channel.get_busy():
                self.music_channel.play(self.ambient, loops=-1)
            self.music_channel.set_volume(0.65)
        except Exception as error:
            print("Music playback error:", error)

    def stop_music(self):
        try:
            if self.music_channel:
                self.music_channel.stop()
        except Exception:
            pass

    def play_sound(self, name):
        if not self.effects_on:
            return
        sound = self.sounds.get(name)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def toggle_music(self):
        self.music_on = not self.music_on
        if self.music_on:
            self.start_music()
        else:
            self.stop_music()
        self.save_settings()

    def toggle_effects(self):
        self.effects_on = not self.effects_on
        self.save_settings()

    # -------------------- DRAW HELPERS --------------------

    def text(self, value, x, y, font=None, color=WHITE, center=False):
        font = font or self.font
        surface = font.render(str(value), True, color)
        rect = surface.get_rect()
        if center:
            rect.center = (int(x), int(y))
        else:
            rect.topleft = (int(x), int(y))
        self.screen.blit(surface, rect)
        return rect

    def draw_background(self):
        w, h = self.get_size()
        size = (w, h)
        if self.background_cache is None or self.background_cache_size != size:
            background = pygame.Surface(size).convert()
            top = (12, 16, 34)
            bottom = (25, 16, 43)
            bands = 80
            for i in range(bands):
                ratio = i / bands
                color = tuple(
                    int(top[c] * (1 - ratio) + bottom[c] * ratio)
                    for c in range(3)
                )
                y = int(i * h / bands)
                next_y = int((i + 1) * h / bands)
                pygame.draw.rect(background, color, (0, y, w, next_y - y + 1))

            glow = pygame.Surface(size, pygame.SRCALPHA)
            pygame.draw.circle(glow, (55, 190, 220, 13), (w // 5, h // 4), 170)
            pygame.draw.circle(glow, (160, 90, 220, 12), (w * 4 // 5, h * 3 // 4), 210)
            pygame.draw.circle(glow, (255, 90, 160, 8), (w // 2, h // 2), 270)
            background.blit(glow, (0, 0))

            for i in range(45):
                x = (i * 197 + 73) % w
                y = (i * 131 + 47) % h
                radius = 1 if i % 4 else 2
                pygame.draw.circle(background, (49, 68, 105), (x, y), radius)

            self.background_cache = background
            self.background_cache_size = size
        self.screen.blit(self.background_cache, (0, 0))

    def panel(self, rect, color=PANEL, border=BORDER, radius=20):
        rect = pygame.Rect(rect)
        pygame.draw.rect(self.screen, (7, 9, 20), rect.move(0, 7), border_radius=radius)
        pygame.draw.rect(self.screen, color, rect, border_radius=radius)
        pygame.draw.rect(self.screen, border, rect, 1, border_radius=radius)
        pygame.draw.line(
            self.screen, (66, 83, 119),
            (rect.x + radius, rect.y + 2),
            (rect.right - radius, rect.y + 2), 1
        )

    def button(self, rect, label, active=False, color=CYAN, font=None, disabled=False):
        rect = pygame.Rect(rect)
        hovered = rect.collidepoint(pygame.mouse.get_pos()) and not disabled
        fill, border, text_color = PANEL2, BORDER, WHITE
        if active:
            fill, border, text_color = (37, 57, 83), color, color
        if hovered:
            fill, border, text_color = (43, 55, 88), color, color
        if disabled:
            fill, border, text_color = (25, 29, 43), (44, 49, 66), MUTED
        pygame.draw.rect(self.screen, (7, 10, 22), rect.move(0, 4), border_radius=13)
        pygame.draw.rect(self.screen, fill, rect, border_radius=13)
        pygame.draw.rect(self.screen, border, rect, 2 if active or hovered else 1, border_radius=13)
        pygame.draw.line(
            self.screen, (76, 91, 125),
            (rect.x + 14, rect.y + 2), (rect.right - 14, rect.y + 2), 1
        )
        self.text(label, rect.centerx, rect.centery, font or self.small, text_color, center=True)
        return rect

    def input_box(self, rect, value, focused=False, placeholder=""):
        rect = pygame.Rect(rect)
        fill = (34, 45, 70) if focused else (28, 36, 59)
        border = CYAN if focused else BORDER
        pygame.draw.rect(self.screen, (7, 10, 22), rect.move(0, 4), border_radius=12)
        pygame.draw.rect(self.screen, fill, rect, border_radius=12)
        pygame.draw.rect(self.screen, border, rect, 2 if focused else 1, border_radius=12)
        shown = value if value else placeholder
        color = WHITE if value else MUTED
        self.text(shown, rect.x + 14, rect.y + 11, self.small, color)

    def get_size(self):
        return self.screen.get_size()

    # -------------------- MENU LAYOUT --------------------

    def menu_layout(self):
        w, h = self.get_size()
        panel_w = min(680, w - 50)
        left = (w - panel_w) // 2
        x = left + 25
        inner_w = panel_w - 50
        gap = 12
        mode_w = (inner_w - gap) // 2
        difficulty_gap = 9
        difficulty_w = (inner_w - 2 * difficulty_gap) // 3
        name_gap = 14
        name_w = (inner_w - name_gap) // 2
        return {
            "panel": pygame.Rect(left, 120, panel_w, h - 205),
            "mode_ai": pygame.Rect(x, 170, mode_w, 40),
            "mode_2p": pygame.Rect(x + mode_w + gap, 170, mode_w, 40),
            "easy": pygame.Rect(x, 250, difficulty_w, 38),
            "medium": pygame.Rect(x + difficulty_w + difficulty_gap, 250, difficulty_w, 38),
            "hard": pygame.Rect(x + 2 * (difficulty_w + difficulty_gap), 250, difficulty_w, 38),
            "symbol_x": pygame.Rect(x, 325, 100, 38),
            "symbol_o": pygame.Rect(x + 112, 325, 100, 38),
            "starter_x": pygame.Rect(x, 397, 150, 38),
            "starter_o": pygame.Rect(x + 162, 397, 150, 38),
            "name1": pygame.Rect(x, 490, name_w, 40),
            "name2": pygame.Rect(x + name_w + name_gap, 490, name_w, 40),
            "start": pygame.Rect(w // 2 - min(270, inner_w) // 2, 548, min(270, inner_w), 46),
            "history": pygame.Rect(x, 605, inner_w, 34),
            "music": pygame.Rect(w // 2 - 155, h - 55, 145, 34),
            "effects": pygame.Rect(w // 2 + 10, h - 55, 145, 34)
        }

    # -------------------- MENU --------------------

    def draw_menu(self):
        w, h = self.get_size()
        r = self.menu_layout()
        self.draw_background()
        self.text("TIC TAC TOE", w // 2, 43, self.large, CYAN, True)
        self.text("ARCADE EDITION", w // 2, 83, self.small, MUTED, True)
        self.panel(r["panel"])

        x = r["panel"].x + 25
        self.text("GAME MODE", x, 139, self.small, MUTED)
        self.button(r["mode_ai"], "VS COMPUTER", self.mode == "AI", CYAN)
        self.button(r["mode_2p"], "2 PLAYERS", self.mode == "2P", PINK)

        self.text("DIFFICULTY", x, 220, self.small, MUTED)
        for key, label in (("easy", "EASY"), ("medium", "MEDIUM"), ("hard", "HARD")):
            self.button(r[key], label, self.difficulty == label.title(), PURPLE, disabled=(self.mode == "2P"))

        self.text("YOUR SYMBOL", x, 295, self.small, MUTED)
        self.button(r["symbol_x"], "X", self.human_symbol == "X", CYAN)
        self.button(r["symbol_o"], "O", self.human_symbol == "O", PINK)

        self.text("WHO STARTS?", x, 367, self.small, MUTED)
        if self.mode == "AI":
            starter_x_label = "YOU (X)" if self.human_symbol == "X" else "COMPUTER (X)"
            starter_o_label = "YOU (O)" if self.human_symbol == "O" else "COMPUTER (O)"
        else:
            starter_x_label = "PLAYER 1 (X)"
            starter_o_label = "PLAYER 2 (O)"
        self.button(r["starter_x"], starter_x_label, self.starting_symbol == "X", CYAN)
        self.button(r["starter_o"], starter_o_label, self.starting_symbol == "O", PINK)

        self.text("PLAYER NAMES", x, 438, self.small, MUTED)
        self.text("PLAYER 1", x, 465, self.small, MUTED)
        self.text("PLAYER 2" if self.mode == "2P" else "COMPUTER", r["name2"].x, 465, self.small, MUTED)
        self.input_box(r["name1"], self.player1_name, self.name_focus == "p1", "Enter player 1 name")
        if self.mode == "2P":
            self.input_box(r["name2"], self.player2_name, self.name_focus == "p2", "Enter player 2 name")
        else:
            self.input_box(r["name2"], "Computer", False)

        self.button(r["start"], "START GAME", True, GREEN, self.font)
        self.button(r["history"], "MATCH HISTORY / STATISTICS", False, PURPLE)
        self.button(r["music"], "MUSIC: ON" if self.music_on else "MUSIC: OFF", self.music_on, CYAN)
        self.button(r["effects"], "SOUND: ON" if self.effects_on else "SOUND: OFF", self.effects_on, PINK)

    def menu_click(self, pos):
        r = self.menu_layout()
        if r["mode_ai"].collidepoint(pos):
            self.mode = "AI"
            self.name_focus = None
            pygame.key.stop_text_input()
            self.save_settings()
            return
        if r["mode_2p"].collidepoint(pos):
            self.mode = "2P"
            self.name_focus = None
            pygame.key.stop_text_input()
            self.save_settings()
            return
        if self.mode == "AI":
            for key, level in (("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")):
                if r[key].collidepoint(pos):
                    self.difficulty = level
                    self.save_settings()
                    return
        if r["symbol_x"].collidepoint(pos):
            self.human_symbol = "X"
            self.save_settings()
            return
        if r["symbol_o"].collidepoint(pos):
            self.human_symbol = "O"
            self.save_settings()
            return
        if r["starter_x"].collidepoint(pos):
            self.starting_symbol = "X"
            self.save_settings()
            return
        if r["starter_o"].collidepoint(pos):
            self.starting_symbol = "O"
            self.save_settings()
            return
        if r["name1"].collidepoint(pos):
            self.name_focus = "p1"
            pygame.key.start_text_input()
            return
        if self.mode == "2P" and r["name2"].collidepoint(pos):
            self.name_focus = "p2"
            pygame.key.start_text_input()
            return
        self.name_focus = None
        pygame.key.stop_text_input()
        if r["start"].collidepoint(pos):
            self.start_game()
            return
        if r["history"].collidepoint(pos):
            self.page = "history"
            self.history_scroll = 0
            return
        if r["music"].collidepoint(pos):
            self.toggle_music()
            return
        if r["effects"].collidepoint(pos):
            self.toggle_effects()
            return
            # -------------------- GAME SETUP --------------------

    def ai_symbol(self):
        return "O" if self.human_symbol == "X" else "X"

    def start_game(self):
        self.player1_name = self.player1_name.strip() or "Player 1"
        self.player2_name = self.player2_name.strip() or "Player 2"
        self.save_settings()
        self.board = [None] * 9
        self.move_stack = []
        self.current_turn = self.starting_symbol
        self.game_over = False
        self.winner = None
        self.winning_line = None
        self.last_move = None
        self.suggested_move = None
        self.ai_due = 0
        self.page = "game"
        self.name_focus = None
        pygame.key.stop_text_input()

        if self.mode == "AI" and self.current_turn == self.ai_symbol():
            self.ai_due = pygame.time.get_ticks() + 450

    def current_player_name(self):
        if self.mode == "AI":
            return self.player1_name if self.current_turn == self.human_symbol else "Computer"
        return self.player1_name if self.current_turn == "X" else self.player2_name

    # -------------------- MOVES --------------------

    def suggest_move(self):
        if self.game_over:
            return

        if self.mode == "AI" and self.current_turn != self.human_symbol:
            return

        opponent = "O" if self.current_turn == "X" else "X"

        self.suggested_move = best_ai_move(
            self.board.copy(),
            self.current_turn,
            opponent
        )

        self.play_sound("click")

    def place_move(self, index):
        if not 0 <= index < 9 or self.game_over or self.board[index] is not None:
            return
        if self.mode == "AI" and self.current_turn != self.human_symbol:
            return

        symbol = self.current_turn
        self.suggested_move = None
        self.board[index] = symbol
        self.move_stack.append((index, symbol))
        self.last_move = index
        self.play_sound("x" if symbol == "X" else "o")

        result = get_winner(self.board)
        if result:
            self.finish_game(result)
            return

        self.current_turn = "O" if symbol == "X" else "X"

        if self.mode == "AI" and self.current_turn == self.ai_symbol():
            self.ai_due = pygame.time.get_ticks() + 450

    def perform_ai_move(self):
        if self.game_over or self.mode != "AI" or self.current_turn != self.ai_symbol():
            return

        moves = [i for i in range(9) if self.board[i] is None]
        if not moves:
            return

        if self.difficulty == "Easy":
            move = random.choice(moves)
        elif self.difficulty == "Medium":
            move = best_ai_move(self.board, self.ai_symbol(), self.human_symbol) if random.random() < 0.55 else random.choice(moves)
        else:
            move = best_ai_move(self.board, self.ai_symbol(), self.human_symbol)

        if move is None:
            return

        symbol = self.current_turn
        self.suggested_move = None
        self.board[move] = symbol
        self.move_stack.append((move, symbol))
        self.last_move = move
        self.play_sound("x" if symbol == "X" else "o")

        result = get_winner(self.board)
        if result:
            self.finish_game(result)
        else:
            self.current_turn = "O" if symbol == "X" else "X"
            self.ai_due = 0

    # -------------------- END GAME / HISTORY --------------------

    def finish_game(self, result):
        if self.game_over:
            return

        self.game_over = True
        self.winner = result
        self.ai_due = 0
        self.winning_line = None

        if result != "DRAW":
            for line in WIN_LINES:
                a, b, c = line
                if self.board[a] == self.board[b] == self.board[c] == result:
                    self.winning_line = line
                    break

        if result == "DRAW":
            self.play_sound("draw")
        elif self.mode == "AI":
            self.play_sound("win" if result == self.human_symbol else "lose")
        else:
            self.play_sound("win")

        if result == "DRAW":
            outcome, winner_name = "Draw", "Draw"
        elif self.mode == "AI":
            if result == self.human_symbol:
                outcome, winner_name = "Win", self.player1_name
            else:
                outcome, winner_name = "Loss", "Computer"
        else:
            if result == "X":
                outcome, winner_name = "Win", self.player1_name
            else:
                outcome, winner_name = "Loss", self.player2_name

        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mode": self.mode,
            "difficulty": self.difficulty if self.mode == "AI" else "-",
            "player1": self.player1_name,
            "player2": "Computer" if self.mode == "AI" else self.player2_name,
            "player1_symbol": self.human_symbol if self.mode == "AI" else "X",
            "winner": result,
            "winner_name": winner_name,
            "outcome": outcome
        }

        self.history.insert(0, record)
        self.history = self.history[:200]
        save_json(HISTORY_FILE, self.history)

    # -------------------- UNDO --------------------

    def undo_move(self):
        if self.game_over or not self.move_stack:
            return

        removed = []
        first_index, first_symbol = self.move_stack.pop()
        self.board[first_index] = None
        removed.append(first_symbol)

        if self.mode == "AI" and first_symbol == self.ai_symbol():
            if self.move_stack:
                index, symbol = self.move_stack[-1]
                if symbol == self.human_symbol:
                    self.move_stack.pop()
                    self.board[index] = None
                    removed.append(symbol)

        self.current_turn = removed[-1]
        self.last_move = self.move_stack[-1][0] if self.move_stack else None
        self.suggested_move = None
        self.winner = None
        self.game_over = False
        self.winning_line = None
        self.ai_due = 0

        if self.mode == "AI" and self.current_turn == self.ai_symbol():
            self.ai_due = pygame.time.get_ticks() + 450

        self.play_sound("click")

    def reset_game(self):
        self.start_game()
            # -------------------- GAME DRAWING --------------------

    def game_board_rect(self):
        w, h = self.get_size()
        board_size = min(390, w - 80, h - 330)
        board_size = max(220, board_size)
        board_x = w // 2 - board_size // 2
        board_y = 205
        if board_y + board_size > h - 125:
            board_y = h - 125 - board_size
        return pygame.Rect(board_x, board_y, board_size, board_size)

    def game_controls(self):
        w, h = self.get_size()
        labels = [
            ("UNDO", 90),
            ("NEW GAME", 115),
            ("MENU", 85),
            ("HISTORY", 95),
            ("MUSIC", 82),
            ("SOUND", 82)
        ]
        gap = 9
        total = sum(width for _, width in labels) + gap * (len(labels) - 1)
        x = (w - total) // 2
        y = h - 78
        result = {}

        for label, width in labels:
            result[label] = pygame.Rect(x, y, width, 42)
            x += width + gap

        return result

    def draw_game(self):
        w, h = self.get_size()
        self.draw_background()

        self.text("TIC TAC TOE", w // 2, 34, self.medium, CYAN, True)

        card_y = 78
        card_w = min(300, (w - 70) // 2)
        left_x = w // 2 - card_w - 12
        right_x = w // 2 + 12

        self.panel((left_x, card_y, card_w, 70))
        self.panel((right_x, card_y, card_w, 70))

        if self.mode == "AI":
            left_symbol = self.human_symbol
            right_symbol = self.ai_symbol()
            right_name = "Computer"
        else:
            left_symbol = "X"
            right_symbol = "O"
            right_name = self.player2_name

        self.text(
            self.player1_name[:17],
            left_x + 16,
            card_y + 12,
            self.small,
            WHITE
        )

        self.text(
            left_symbol,
            left_x + card_w - 35,
            card_y + 15,
            self.medium,
            CYAN if left_symbol == "X" else PINK
        )

        self.text(
            right_name[:17],
            right_x + 16,
            card_y + 12,
            self.small,
            WHITE
        )

        self.text(
            right_symbol,
            right_x + card_w - 35,
            card_y + 15,
            self.medium,
            CYAN if right_symbol == "X" else PINK
        )

        if self.game_over:
            if self.winner == "DRAW":
                status, status_color = "IT'S A DRAW!", YELLOW

            elif self.mode == "AI":
                status = (
                    "YOU WIN!"
                    if self.winner == self.human_symbol
                    else "COMPUTER WINS!"
                )
                status_color = (
                    GREEN
                    if self.winner == self.human_symbol
                    else RED
                )

            else:
                status = (
                    f"{self.player1_name if self.winner == 'X' else self.player2_name} WINS!"
                )
                status_color = GREEN

        else:
            status = f"{self.current_player_name()}'S TURN"
            status_color = CYAN if self.current_turn == "X" else PINK

        self.text(
            status,
            w // 2,
            174,
            self.medium,
            status_color,
            True
        )

        board_rect = self.game_board_rect()
        board_size = board_rect.width
        board_x, board_y = board_rect.topleft
        cell = board_size / 3

        self.panel(board_rect, PANEL, BORDER, 20)

        for i in (1, 2):
            line_x = int(board_x + cell * i)
            line_y = int(board_y + cell * i)

            pygame.draw.line(
                self.screen,
                BORDER,
                (line_x, board_y + 15),
                (line_x, board_y + board_size - 15),
                3
            )

            pygame.draw.line(
                self.screen,
                BORDER,
                (board_x + 15, line_y),
                (board_x + board_size - 15, line_y),
                3
            )

        for index, value in enumerate(self.board):
            row, col = divmod(index, 3)

            cx = board_x + col * cell + cell / 2
            cy = board_y + row * cell + cell / 2

            # Highlight the suggested move
            if index == self.suggested_move and not self.game_over:
                suggestion_rect = pygame.Rect(
                    int(board_x + col * cell + 8),
                    int(board_y + row * cell + 8),
                    int(cell - 16),
                    int(cell - 16)
                )

                pygame.draw.rect(
                    self.screen,
                    GREEN,
                    suggestion_rect,
                    5,
                    border_radius=12
                )

            if value:
                color = CYAN if value == "X" else PINK
                self.text(
                    value,
                    cx,
                    cy,
                    self.symbol_font,
                    color,
                    True
                )

            if index == self.last_move and not self.game_over:
                pygame.draw.circle(
                    self.screen,
                    YELLOW,
                    (int(cx), int(cy)),
                    5
                )

        if self.winning_line:
            a, _, c = self.winning_line

            def center_of(index):
                row, col = divmod(index, 3)
                return (
                    int(board_x + col * cell + cell / 2),
                    int(board_y + row * cell + cell / 2)
                )

            pygame.draw.line(
                self.screen,
                GREEN,
                center_of(a),
                center_of(c),
                8
            )

        controls = self.game_controls()

        for label, rect in controls.items():
            active = (
                (label == "MUSIC" and self.music_on)
                or (label == "SOUND" and self.effects_on)
            )
            self.button(rect, label, active, CYAN)

        if self.game_over:
            self.text(
                "Choose NEW GAME to play again",
                w // 2,
                h - 104,
                self.small,
                MUTED,
                True
            )

        elif self.suggested_move is not None:
            row, col = divmod(self.suggested_move, 3)

            self.text(
                f"SUGGESTED MOVE: ROW {row + 1}, COLUMN {col + 1}",
                w // 2,
                h - 104,
                self.small,
                GREEN,
                True
            )

        else:
            self.text(
                "PRESS H FOR MOVE SUGGESTION",
                w // 2,
                h - 104,
                self.small,
                MUTED,
                True
            )

    def game_click(self, pos):
        board_rect = self.game_board_rect()

        if board_rect.collidepoint(pos) and not self.game_over:
            if self.mode == "AI" and self.current_turn != self.human_symbol:
                return

            cell = board_rect.width / 3
            col = int((pos[0] - board_rect.x) // cell)
            row = int((pos[1] - board_rect.y) // cell)
            index = row * 3 + col

            if 0 <= index < 9:
                self.place_move(index)

            return

        for label, rect in self.game_controls().items():
            if rect.collidepoint(pos):
                self.play_sound("click")

                if label == "UNDO":
                    self.undo_move()

                elif label == "NEW GAME":
                    self.reset_game()

                elif label == "MENU":
                    self.page = "menu"

                elif label == "HISTORY":
                    self.page = "history"
                    self.history_scroll = 0

                elif label == "MUSIC":
                    self.toggle_music()

                elif label == "SOUND":
                    self.toggle_effects()

                return

    # -------------------- STATISTICS --------------------

    def get_stats(self):
        wins = losses = draws = 0

        for item in self.history:
            outcome = item.get("outcome")

            if outcome == "Win":
                wins += 1
            elif outcome == "Loss":
                losses += 1
            elif outcome == "Draw":
                draws += 1

        return wins, losses, draws

    # -------------------- HISTORY PAGE --------------------

    def draw_history(self):
        w, h = self.get_size()
        self.draw_background()

        self.text(
            "MATCH HISTORY",
            w // 2,
            40,
            self.large,
            PURPLE,
            True
        )

        wins, losses, draws = self.get_stats()

        stat_y, stat_gap = 100, 12
        stat_w = min(200, (w - 70) // 3)
        total = stat_w * 3 + stat_gap * 2
        start = (w - total) // 2

        stats = [
            ("WINS", wins, GREEN),
            ("LOSSES", losses, RED),
            ("DRAWS", draws, YELLOW)
        ]

        for i, (label, value, color) in enumerate(stats):
            x = start + i * (stat_w + stat_gap)

            self.panel((x, stat_y, stat_w, 78))
            self.text(
                label,
                x + stat_w // 2,
                stat_y + 21,
                self.small,
                MUTED,
                True
            )
            self.text(
                value,
                x + stat_w // 2,
                stat_y + 51,
                self.medium,
                color,
                True
            )

        list_rect = pygame.Rect(35, 205, w - 70, h - 290)
        self.panel(list_rect)

        self.text("DATE", list_rect.x + 18, list_rect.y + 16, self.small, MUTED)
        self.text("PLAYERS", list_rect.x + 205, list_rect.y + 16, self.small, MUTED)
        self.text("MODE", list_rect.x + 500, list_rect.y + 16, self.small, MUTED)
        self.text("RESULT", list_rect.right - 120, list_rect.y + 16, self.small, MUTED)

        pygame.draw.line(
            self.screen,
            BORDER,
            (list_rect.x + 15, list_rect.y + 44),
            (list_rect.right - 15, list_rect.y + 44),
            1
        )

        row_height = 48
        content_y = list_rect.y + 55
        visible_height = list_rect.height - 65

        if not self.history:
            self.text(
                "No matches played yet.",
                w // 2,
                list_rect.centery,
                self.font,
                MUTED,
                True
            )

        else:
            visible_rows = max(1, visible_height // row_height)
            max_scroll = max(0, len(self.history) - visible_rows)
            self.history_scroll = max(
                0,
                min(self.history_scroll, max_scroll)
            )

            old_clip = self.screen.get_clip()

            self.screen.set_clip(
                pygame.Rect(
                    list_rect.x + 5,
                    content_y,
                    list_rect.width - 10,
                    visible_height
                )
            )

            visible_history = self.history[
                self.history_scroll:self.history_scroll + visible_rows + 1
            ]

            for index, item in enumerate(visible_history):
                y = content_y + index * row_height

                if index % 2 == 0:
                    pygame.draw.rect(
                        self.screen,
                        (27, 34, 54),
                        (list_rect.x + 8, y, list_rect.width - 16, row_height - 2),
                        border_radius=7
                    )

                date = item.get("date", "-")
                p1 = item.get("player1", "Player 1")
                p2 = item.get("player2", "Player 2")
                mode = item.get("mode", "-")
                result = item.get("outcome", "-")

                self.text(
                    date,
                    list_rect.x + 18,
                    y + 13,
                    self.small,
                    MUTED
                )

                self.text(
                    f"{p1[:12]} vs {p2[:12]}",
                    list_rect.x + 205,
                    y + 13,
                    self.small,
                    WHITE
                )

                self.text(
                    mode,
                    list_rect.x + 500,
                    y + 13,
                    self.small,
                    CYAN
                )

                result_color = (
                    GREEN if result == "Win"
                    else RED if result == "Loss"
                    else YELLOW if result == "Draw"
                    else WHITE
                )

                self.text(
                    result,
                    list_rect.right - 120,
                    y + 13,
                    self.small,
                    result_color
                )

            self.screen.set_clip(old_clip)

        self.button(
            (w // 2 - 100, h - 65, 200, 42),
            "BACK TO MENU",
            True,
            CYAN
        )

    # -------------------- EVENTS --------------------

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.VIDEORESIZE:
            self.pending_resize = (
                max(MIN_WIDTH, event.w),
                max(MIN_HEIGHT, event.h)
            )
            self.resize_event_time = pygame.time.get_ticks()
            return

        if event.type == pygame.TEXTINPUT and self.page == "menu":
            if self.name_focus == "p1":
                self.player1_name += event.text
            elif self.name_focus == "p2":
                self.player2_name += event.text
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.page in ("game", "history"):
                    self.page = "menu"
                else:
                    self.name_focus = None
                    pygame.key.stop_text_input()
                return

            if self.page == "menu" and self.name_focus:
                if event.key == pygame.K_BACKSPACE:
                    if self.name_focus == "p1":
                        self.player1_name = self.player1_name[:-1]
                    elif self.name_focus == "p2":
                        self.player2_name = self.player2_name[:-1]

                    self.save_settings()

                elif event.key == pygame.K_RETURN:
                    if self.name_focus == "p1" and self.mode == "2P":
                        self.name_focus = "p2"
                    else:
                        self.name_focus = None
                        pygame.key.stop_text_input()

                    self.save_settings()

                return

            if self.page == "game":
                if event.key == pygame.K_r:
                    self.reset_game()

                elif event.key == pygame.K_u:
                    self.undo_move()

                elif event.key == pygame.K_h:
                    self.suggest_move()

            if self.page == "history":
                if event.key == pygame.K_DOWN:
                    self.history_scroll += 1

                elif event.key == pygame.K_UP:
                    self.history_scroll = max(
                        0,
                        self.history_scroll - 1
                    )

        if event.type == pygame.MOUSEWHEEL and self.page == "history":
            self.history_scroll = max(
                0,
                self.history_scroll - event.y * 2
            )

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.page == "menu":
                self.menu_click(event.pos)

            elif self.page == "game":
                self.game_click(event.pos)

            elif self.page == "history":
                w, h = self.get_size()
                back_rect = pygame.Rect(
                    w // 2 - 100,
                    h - 65,
                    200,
                    42
                )

                if back_rect.collidepoint(event.pos):
                    self.page = "menu"

    # -------------------- UPDATE / DRAW --------------------

    def update(self):
        if (
            self.page == "game"
            and self.mode == "AI"
            and not self.game_over
            and self.current_turn == self.ai_symbol()
            and self.ai_due
            and pygame.time.get_ticks() >= self.ai_due
        ):
            self.perform_ai_move()

        if self.music_on:
            self.start_music()

    def draw(self):
        if self.page == "menu":
            self.draw_menu()

        elif self.page == "game":
            self.draw_game()

        elif self.page == "history":
            self.draw_history()

        pygame.display.flip()

    # -------------------- MAIN LOOP --------------------

    def run(self):
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)

            if (
                self.pending_resize
                and pygame.time.get_ticks() - self.resize_event_time >= 100
            ):
                new_size = self.pending_resize
                self.pending_resize = None

                if self.get_size() != new_size:
                    self.screen = pygame.display.set_mode(
                        new_size,
                        pygame.RESIZABLE
                    )
                    self.background_cache = None
                    self.background_cache_size = None

            self.update()
            self.draw()
            self.clock.tick(FPS)

        self.save_settings()
        self.stop_music()
        pygame.quit()


if __name__ == "__main__":
    try:
        app = TicTacToeApp()
        app.run()

    except Exception as error:
        pygame.quit()
        print("\nThe game encountered an error:")
        print(error)
        input("\nPress Enter to close...")