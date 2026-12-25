
"""Core rules for Tic-Tac-Toe Arcade."""

EMPTY = ""
HUMAN = "X"
AI = "O"

WINNING_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)


def create_board():
    return [EMPTY] * 9


def get_available_moves(board):
    return [
        i for i, cell in enumerate(board)
        if cell == EMPTY
    ]


def check_winner(board):
    for line in WINNING_LINES:
        a, b, c = line

        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line

    return None, None


def make_move(board, position, symbol):
    if symbol not in (HUMAN, AI):
        return False

    if not isinstance(position, int):
        return False

    if not 0 <= position < 9:
        return False

    if board[position] != EMPTY:
        return False

    board[position] = symbol
    return True


def is_draw(board):
    winner, _ = check_winner(board)

    return (
        winner is None
        and not get_available_moves(board)
    )


def game_result(board):
    winner, _ = check_winner(board)

    if winner:
        return winner

    if is_draw(board):
        return "DRAW"

    return None
