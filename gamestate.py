from random import randint

class GameState:
    def __init__(self, nr_stones = 7):
        # Simple path
        self.path_length = 14
        self.path_to_row = [[None] + [2]*4 + [1]*8 + [2]*2,
                            [None] + [0]*4 + [1]*8 + [0]*2]
        self.path_to_col = [[None, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7, 7, 6]]*2

        # 0 = P0, 1 = P1, 2 = Empty, 3 = Off board
        self.spaces = [ [2, 2, 2, 2, 3, 3, 2, 2],
                        [2, 2, 2, 2, 2, 2, 2, 2],
                        [2, 2, 2, 2, 3, 3, 2, 2] ]
        self.nr_dice = 4

        self.height = 3
        self.width = 8
        self.stock = [nr_stones, nr_stones]
        self.home = [0, 0]
        self.stones = [[], []]

        self.last_roll = 0
        self.current_player = randint(0, 1)
        self.has_rolled = False

    def path_coords(self, player_no, path_pos):
        assert path_pos <= self.path_length
        row = self.path_to_row[player_no][path_pos]
        col = self.path_to_col[player_no][path_pos]
        assert row >= 0 and row < self.height
        assert col >= 0 and col < self.width
        assert self.get_space(row, col) < 3
        return (row, col)

    def __add_stone(self, player_no, path_pos):
        assert path_pos <= self.path_length
        row, col = self.path_coords(player_no, path_pos)
        assert self.spaces[row][col] == 2
        self.spaces[row][col] = player_no
        self.stones[player_no].append(path_pos)

    def __remove_stone(self, player_no, path_pos):
        assert path_pos in self.stones[player_no]
        self.stones[player_no].remove(path_pos)
        row, col = self.path_coords(player_no, path_pos)
        self.spaces[row][col] = 2

    def is_legal_move(self, path_from, player_no = None, roll = None):
        if player_no == None:
            player_no = self.get_current_player()
        if roll == None:
            roll = self.get_current_roll()
        assert path_from >= 0 and path_from <= self.path_length

        if path_from != 0 and \
           self.get_path_space(player_no, path_from) != player_no:
            return False
        if path_from == 0 and self.get_stock(player_no) < 1:
            return False
        path_to = path_from + roll
        if path_to == 0:
            return False
        if path_to > self.path_length: # and we don't require an exact roll
            return True
        if self.get_path_space(player_no, path_to) == player_no:
            return False
        return True

    def move(self, path_from, player_no = None, roll = None):
        if player_no == None:
            player_no = self.get_current_player()
        if roll == None:
            roll = self.get_current_roll()
        assert self.is_legal_move(path_from, player_no, roll)
        if path_from == 0:
            self.stock[player_no] -= 1
        else:
            self.__remove_stone(player_no, path_from)
        path_to = path_from + roll
        if path_to > self.path_length: # and we don't require an exact roll
            self.home[player_no] += 1
        else:
            if self.get_path_space(player_no, path_to) == 1-player_no:
                self.__remove_stone(player_no-1,
                                    self.__other_path(player_no, path_to))
                self.stock[1-player_no] += 1
            self.__add_stone(player_no, path_to)

    def __roll(self):
        self.last_roll = 0
        for i in range(self.nr_dice):
            self.last_roll += randint(0, 1)
        print "Roll: " + str(self.last_roll)
        self.has_rolled = True

    def __other_path(self, player_no, path_pos):
        row, col = self.path_coords(player_no, path_pos)
        for i in range(self.path_length + 1):
            if self.path_to_row[player_no-1][i] == row and \
               self.path_to_col[player_no-1][i] == col:
                return i

    def get_space(self, row, col):
        return self.spaces[row][col]

    def get_path_space(self, player_no, path_pos):
        if path_pos == 0:
            return None
        row, col = self.path_coords(player_no, path_pos)
        return self.get_space(row, col)

    def get_stock(self, player_no):
        return self.stock[player_no]

    def get_home(self, player_no):
        return self.home[player_no]

    def get_stones(self, player_no):
        return self.stones[player_no]

    def get_current_player(self):
        return self.current_player

    def get_current_roll(self):
        if not self.has_rolled:
            self.__roll()
        return self.last_roll

    def get_winner(self):
        for player_no in [0, 1]:
            if not (self.get_stones(player_no) or self.get_stock(player_no)):
                print "Winner! P" + str(player_no)
                return player_no
        return None

    def is_game_finished(self):
        return self.get_winner() != None

    # Commands that can be sent to the game state
    def send_move(self, path_pos):
        if not (path_pos == None or type(path_pos) is int):
            print "Error, invalid type!"
            return
        elif path_pos == None:
            # TODO: replace by "if current_moves == []"
            if self.get_current_roll() != 0:
                print "Error, you have to move!"
                return;
            print "No move"
        elif path_pos < 0 or path_pos > self.path_length:
            print "Error, path_pos out of range!"
            return
        else:
            if self.is_legal_move(path_pos,
                                  self.get_current_player(),
                                  self.get_current_roll()):
                self.move(path_pos,
                          self.get_current_player(),
                          self.get_current_roll())
            else:
                print "Error, illegal move"

        # Change player
        self.current_player = 1 - self.current_player
        self.has_rolled = False
