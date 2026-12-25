
"""Difficulty-aware Tic-Tac-Toe AI using Minimax and Alpha-Beta."""

import random

from game_logic import (
    get_available_moves,
    check_winner
)


def _score(board, depth, me, other):
    winner, _ = check_winner(board)

    if winner == me:
        return 10 - depth

    if winner == other:
        return depth - 10

    if not get_available_moves(board):
        return 0

    return None


def minimax(
    board,
    depth,
    maximizing,
    me,
    other,
    alpha=float("-inf"),
    beta=float("inf")
):
    result = _score(board, depth, me, other)

    if result is not None:
        return result

    if maximizing:
        best = float("-inf")

        for move in get_available_moves(board):
            board[move] = me

            value = minimax(
                board,
                depth + 1,
                False,
                me,
                other,
                alpha,
                beta
            )

            board[move] = ""

            best = max(best, value)
            alpha = max(alpha, best)

            if beta <= alpha:
                break

        return best

    best = float("inf")

    for move in get_available_moves(board):
        board[move] = other

        value = minimax(
            board,
            depth + 1,
            True,
            me,
            other,
            alpha,
            beta
        )

        board[move] = ""

        best = min(best, value)
        beta = min(beta, best)

        if beta <= alpha:
            break

    return best


def ranked_moves(board, player="O", opponent="X"):
    """Return legal moves from best to worst."""

    moves = get_available_moves(board)
    ranked = []

    for move in moves:
        board[move] = player

        value = minimax(
            board,
            1,
            False,
            player,
            opponent
        )

        board[move] = ""

        ranked.append((value, move))

    ranked.sort(reverse=True)

    return [move for _, move in ranked]


def find_best_move(
    board,
    player="O",
    opponent="X",
    difficulty="Hard"
):
    """Choose a move based on the selected difficulty."""

    moves = get_available_moves(board)

    if not moves:
        return None

    ranked = ranked_moves(
        board,
        player,
        opponent
    )

    difficulty = difficulty.lower()

    mistake_chance = {
        "easy": 0.78,
        "medium": 0.38,
        "hard": 0.12
    }.get(difficulty, 0.12)

    if len(ranked) > 1 and random.random() < mistake_chance:

        weaker = ranked[
            max(1, len(ranked) // 2):
        ]

        return random.choice(
            weaker or ranked[1:]
        )

    return ranked[0]


def get_available_moves_safe(board):
    return get_available_moves(board)
