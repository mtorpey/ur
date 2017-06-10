from ruleset import *
from random import randint

class IllegalMoveError(Exception):
    pass

class GameState:
    def __init__(self, ruleset_file=None):
        self.__ruleset = RuleSet(ruleset_file)

        # Board information (hard-coded)
        # 0 = P0, 1 = P1, 2 = Empty, 3 = Off board
        self.__spaces = [ [2, 2, 2, 2, 3, 3, 2, 2],
                          [2, 2, 2, 2, 2, 2, 2, 2],
                          [2, 2, 2, 2, 3, 3, 2, 2] ]
        self.__height = len(self.__spaces)
        self.__width = len(self.__spaces[0])
        self.__rosette_rows = [0, 0, 1, 2, 2]
        self.__rosette_cols = [0, 6, 3, 0, 6]

        # Play variables
        self.__stock = [self.__ruleset.nr_stones()] * 2
        self.__home = [0, 0]
        self.__stones = [[], []]

        self.__last_roll = 0
        self.__current_player = randint(0, 1)
        self.__has_rolled = False
        self.__extra_turn = False

    ####################
    # Private functions
    ####################
    def __add_stone(self, player_no, path_pos):
        assert path_pos <= self.__ruleset.path_length()
        row, col = self.path_coords(player_no, path_pos)
        assert self.__spaces[row][col] == 2
        self.__spaces[row][col] = player_no
        self.__stones[player_no].append(path_pos)

    def __remove_stone(self, player_no, path_pos):
        assert path_pos in self.__stones[player_no]
        self.__stones[player_no].remove(path_pos)
        row, col = self.path_coords(player_no, path_pos)
        self.__spaces[row][col] = 2

    def __move(self, path_from, player_no = None, roll_value = None):
        if player_no == None:
            player_no = self.get_current_player()
        if roll_value == None:
            roll_value = self.get_current_roll_value()
        assert self.is_legal_move(path_from, player_no, roll_value)
        if path_from == 0:
            self.__stock[player_no] -= 1
        else:
            self.__remove_stone(player_no, path_from)
        path_to = path_from + roll_value
        if path_to > self.__ruleset.path_length(): # we assume this is legal
            self.__home[player_no] += 1
        else:
            if self.get_path_space(player_no, path_to) == 1-player_no:
                self.__remove_stone(1-player_no,
                                    self.__other_path(player_no, path_to))
                self.__stock[1-player_no] += 1
            self.__add_stone(player_no, path_to)
            # Extra turn for rosette?
            if (self.__ruleset.rosette_extra_turn() and
                self.is_rosette_path(player_no, path_to)):
                self.__extra_turn = True

        # Extra turn for special roll?
        if self.__ruleset.is_extra_turn_move(roll_value):
            self.__extra_turn = True

    def __roll(self):
        self.__last_roll = 0
        for i in range(self.__ruleset.nr_dice()):
            self.__last_roll += randint(0, 1)
        self.__has_rolled = True

    def __other_path(self, player_no, path_pos):
        row, col = self.path_coords(player_no, path_pos)
        for i in range(self.__ruleset.path_length() + 1):
            if (self.__ruleset.path_to_row(1-player_no, i) == row and
                self.__ruleset.path_to_col(1-player_no, i) == col):
                return i

    #########################
    # Public const functions
    #########################
    def get_width(self):
        return self.__width

    def get_height(self):
        return self.__height
    
    def is_legal_move(self, path_from, player_no = None, roll_value = None):
        if player_no == None:
            player_no = self.get_current_player()
        if roll_value == None:
            roll_value = self.get_current_roll_value()

        # Has to at least be a proper square
        assert type(path_from) is int
        assert path_from >= 0 and path_from <= self.__ruleset.path_length()

        if path_from != 0 and \
           self.get_path_space(player_no, path_from) != player_no:
            return False
        if path_from == 0 and self.get_stock(player_no) < 1:
            return False
        path_to = path_from + roll_value
        if path_to == 0:
            return False
        if path_to > self.__ruleset.path_length():
            return (path_to == self.__ruleset.path_length() + 1 or
                    not self.__ruleset.exact_roll_bearoff())
        space_to = self.get_path_space(player_no, path_to)
        if space_to == player_no:
            return False
        if (self.__ruleset.rosette_safe_square() and
            self.is_rosette_path(player_no, path_to) and
            space_to == 1-player_no):
            return False
        return True

    def get_legal_moves(self, player_no = None, roll_value = None):
        if player_no == None:
            player_no = self.get_current_player()
        if roll_value == None:
            roll_value = self.get_current_roll_value()

        moves = []
        return [i for i in [0] + sorted(self.get_stones(player_no))
                if self.is_legal_move(i, player_no, roll_value)]

    def path_coords(self, player_no, path_pos):
        assert path_pos <= self.__ruleset.path_length()
        row = self.__ruleset.path_to_row(player_no, path_pos)
        col = self.__ruleset.path_to_col(player_no, path_pos)
        assert row >= 0 and row < self.__height
        assert col >= 0 and col < self.__width
        assert self.get_space(row, col) < 3
        return (row, col)

    def get_space(self, row, col):
        return self.__spaces[row][col]

    def get_path_space(self, player_no, path_pos):
        if path_pos == 0:
            return None
        row, col = self.path_coords(player_no, path_pos)
        return self.get_space(row, col)

    def get_stock(self, player_no):
        return self.__stock[player_no]

    def get_home(self, player_no):
        return self.__home[player_no]

    def get_stones(self, player_no):
        return self.__stones[player_no]

    def get_current_player(self):
        return self.__current_player

    def is_rosette(self, row, col):
        for i in range(len(self.__rosette_rows)):
            if self.__rosette_rows[i] == row and self.__rosette_cols[i] == col:
                return True
        return False

    def is_rosette_path(self, player_no, path_pos):
        row, col = self.path_coords(player_no, path_pos)
        return self.is_rosette(row, col)

    def get_winner(self):
        for player_no in [0, 1]:
            if not (self.get_stones(player_no) or self.get_stock(player_no)):
                return player_no
        return None

    def is_game_finished(self):
        return self.get_winner() != None

    ##################
    # Public commands
    ##################
    def get_current_roll(self):
        if not self.__has_rolled:
            self.__roll()
        return self.__last_roll

    def get_current_roll_value(self):
        return self.__ruleset.roll_value(self.get_current_roll())

    def send_move(self, path_pos):
        if not (path_pos == None or type(path_pos) is int):
            raise TypeError
        elif path_pos == None:
            if self.get_legal_moves():
                raise IllegalMoveError
            # Otherwise do nothing
        elif path_pos < 0 or path_pos > self.__ruleset.path_length():
            raise ValueError
        else:
            if self.is_legal_move(path_pos,
                                  self.get_current_player(),
                                  self.get_current_roll_value()):
                self.__move(path_pos,
                            self.get_current_player(),
                            self.get_current_roll_value())
            else:
                raise IllegalMoveError

        # Change player
        if not self.__extra_turn:
            self.__current_player = 1 - self.__current_player
        self.__has_rolled = False
        self.__extra_turn = False
