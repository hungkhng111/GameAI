import time
import csv
# Bỏ qua import pygame và ui.display
from game.board import Board
from game.logic import check_game_over
# Import AI
from ai.algorithms import get_random_move, get_best_move


def run_single_game(ai_mode="AI", depth=3):
    """
    Chạy 1 ván game từ đầu đến cuối không có giao diện.
    Trả về dict chứa kết quả thống kê.
    """
    # 1. Khởi tạo
    game_board = Board()
    score = 0
    move_count = 0
    node_visited_in_game = 0
    move_to_visited = 0
    start_time = time.time()

    # 2. Vòng lặp game (Thay thế while running của Pygame)
    while True:
        # Kiểm tra Game Over trước mỗi lượt
        if check_game_over(game_board.grid):
            break

        move_func = None

        # 3. AI suy nghĩ (Logic trích từ phần B của bạn)
        if ai_mode == "Random":
            move_func = get_random_move(game_board.grid)
        elif ai_mode == "AI":
            # Gọi AI Expectimax
            move_func, node_visited = get_best_move(game_board.grid, depth=depth)
            move_to_visited += 1
            node_visited_in_game += node_visited
        # 4. Thực hiện nước đi
        if move_func:
            new_grid, changed, points = move_func(game_board.grid)

            if changed:
                game_board.grid = new_grid
                game_board.add_new_tile()
                score += points
                move_count += 1
            else:
                # Trường hợp AI trả về nước đi nhưng không di chuyển được (Hiếm, coi như tắc đường)
                break
        else:
            # AI không tìm được nước đi (Thường là đã Game Over nhưng check_game_over chưa bắt kịp)
            break

    # 5. Kết thúc ván game, tổng hợp số liệu
    end_time = time.time()
    duration = end_time - start_time
    max_tile = 0  # Giả sử class Board có hàm này, nếu chưa có thì viết thêm logic tìm max

    # Nếu Board chưa có hàm get_max_tile, dùng đoạn này:
    # if not hasattr(game_board, 'get_max_tile'):
    #     max_tile = 0
    for row in game_board.grid:
        max_tile = max(max_tile, max(row))

    return {
        "score": score,
        "max_tile": max_tile,
        "moves": move_count,
        "average_node_visited": node_visited_in_game / move_to_visited,
        "time": duration,
        "avg_time_per_move": duration / move_count if move_count > 0 else 0
    }


def run_benchmark(iterations=10, depth=3):
    """
    Hàm chạy thực nghiệm nhiều lần
    """
    print(f"--- BẮT ĐẦU CHẠY {iterations} VÁN (Depth={depth}) ---")
    results = []

    wins = 0  # Số lần đạt 2048
    stuck_512 = 0  # Số lần chỉ đạt <= 512

    for i in range(iterations):
        print(f"Đang chạy ván {i + 1}/{iterations}...", end="\r")

        # Gọi hàm chạy đơn lẻ
        res = run_single_game(ai_mode="AI", depth=depth)
        results.append(res)

        if res['max_tile'] >= 2048: wins += 1
        if res['max_tile'] <= 512: stuck_512 += 1

    print(f"\n--- HOÀN THÀNH ---")
    print(f"Tỷ lệ đạt 2048: {wins}/{iterations} ({wins / iterations * 100}%)")
    print(f"Tỷ lệ kẹt <= 512: {stuck_512}/{iterations} ({stuck_512 / iterations * 100}%)")

    # Lưu ra CSV
    filename = f"new_benchmark_depth_{depth}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Run", "Score", "Max Tile", "Moves", "Total Time", "Sec/Move", "Avg Node Visited"])
        for idx, r in enumerate(results):
            writer.writerow(
                [idx + 1,
                 r['score'],
                 r['max_tile'],
                 r['moves'],
                 round(r['time'], 2),
                 round(r['avg_time_per_move'], 4),
                 round(r['average_node_visited'], 2),
                 ])
    print(f"Đã lưu kết quả vào {filename}")


if __name__ == "__main__":
    # Chạy thử 50 ván với Depth 3
    run_benchmark(iterations=50, depth=4)

