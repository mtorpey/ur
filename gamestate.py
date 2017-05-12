class GameState:
    def __init__(self, nr_stones = 7):
        self.path_length = 14
        self.path_to_row = [None] + [2]*4 + [1]*8 + [2]*2
        self.path_to_col = [None, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7, 7, 6]

        self.spaces = [ [2, 2, 2, 2, 3, 3, 2, 2],
                        [2, 2, 2, 2, 2, 2, 2, 2],
                        [2, 2, 2, 2, 3, 3, 2, 2] ]
        self.stock = [nr_stones, nr_stones]
        self.home = [0, 0]

    def add_stone(self, player_no, path_pos):
        assert path_pos <= self.path_length
        assert self.spaces[self.path_to_row[path_pos]][self.path_to_col[path_pos]] == 2
        self.stock[player_no] -= 1
        self.spaces[self.path_to_row[path_pos]][self.path_to_col[path_pos]] = player_no

    def contents(self, row, col):
        return self.spaces[row][col]

    def get_stock(self, player_no):
        return self.stock[player_no]
