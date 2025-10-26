import random

class Game2048:
    def __init__(self):
        self.size = 4
        self.board = [[0] * self.size for _ in range(self.size)]
        self.add_new_tile()
        self.add_new_tile()

    def add_new_tile(self):
        empty_tiles = [(r, c) for r in range(self.size) for c in range(self.size) if self.board[r][c] == 0]
        if empty_tiles:
            r, c = random.choice(empty_tiles)
            self.board[r][c] = 2 if random.random() < 0.9 else 4

    def compress(self, row):
        new_row = [num for num in row if num != 0]
        return new_row + [0] * (self.size - len(new_row))

    def merge(self, row):
        for i in range(self.size - 1):
            if row[i] == row[i + 1] and row[i] != 0:
                row[i] *= 2
                row[i + 1] = 0
        return row

    def move_left(self):
        changed = False
        for r in range(self.size):
            compressed = self.compress(self.board[r])
            merged = self.merge(compressed)
            new_row = self.compress(merged)
            if self.board[r] != new_row:
                changed = True
            self.board[r] = new_row
        return changed

    def rotate_clockwise(self):
        self.board = [list(reversed(col)) for col in zip(*self.board)]

    def move(self, direction):
        moved = False
        if direction == "UP":
            self.rotate_clockwise()
            self.rotate_clockwise()
            self.rotate_clockwise()
            moved = self.move_left()
            self.rotate_clockwise()
        elif direction == "DOWN":
            self.rotate_clockwise()
            moved = self.move_left()
            self.rotate_clockwise()
            self.rotate_clockwise()
            self.rotate_clockwise()
        elif direction == "LEFT":
            moved = self.move_left()
        elif direction == "RIGHT":
            self.rotate_clockwise()
            self.rotate_clockwise()
            moved = self.move_left()
            self.rotate_clockwise()
            self.rotate_clockwise()
        if moved:
            self.add_new_tile()

    def is_game_over(self):
        temp_game = Game2048()
        temp_game.board = [row[:] for row in self.board]
        for direction in ["UP", "DOWN", "LEFT", "RIGHT"]:
            temp_game.move(direction)
            if temp_game.board != self.board:
                return False
        return True

    def get_max_tile(self):
        return max(max(row) for row in self.board)

    def get_best_move(self):
        return max([max(row) for row in self.board])  # Для примера используем максимальную плитку как лучший ход
