"""Quick correctness checks and a small Minimax/Alpha-Beta comparison."""
from ai import find_best_move, minimax, alpha_beta, get_available_moves


def run_tests():
    # Must take the immediate winning move at index 2.
    board = ["X", "X", "", "O", "O", "", "", "", ""]
    move = find_best_move(board, player="O", opponent="X")
    assert move == 5, f"Expected winning move 5, got {move}"

    # Must block X from winning at index 2.
    board = ["X", "X", "", "", "O", "", "", "", ""]
    move = find_best_move(board, player="O", opponent="X")
    assert move == 2, f"Expected blocking move 2, got {move}"

    # Neither algorithm may mutate the caller's board.
    board = ["X", "", "", "", "O", "", "", "", ""]
    original = board.copy()
    find_best_move(board, player="O", opponent="X", use_alpha_beta=True)
    assert board == original, "AI changed the original board"

    print("All basic AI tests passed.")


def compare_algorithms():
    samples = [
        ["X", "", "", "", "O", "", "", "", ""],
        ["X", "O", "X", "", "O", "", "", "", ""],
        ["", "X", "", "O", "", "", "", "", "X"],
    ]
    print("\nAlgorithm comparison")
    print("Board | Minimax move/time | Alpha-Beta move/time/nodes")
    for index, board in enumerate(samples, 1):
        mm_move, mm_stats = find_best_move(board, "O", "X", False, True)
        ab_move, ab_stats = find_best_move(board, "O", "X", True, True)
        print(
            f"{index} | {mm_move} / {mm_stats['time_ms']} ms | "
            f"{ab_move} / {ab_stats['time_ms']} ms / {ab_stats['nodes']} nodes"
        )


if __name__ == "__main__":
    run_tests()
    compare_algorithms()
