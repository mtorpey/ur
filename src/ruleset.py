import ConfigParser
import re
import sys

from os.path import dirname, isfile

DEFAULT_RULESET_FILE = (dirname(sys.argv[0]) +
                        "/../rulesets/default.ruleset")

class RuleSet:
    class BadRuleSetError(Exception):
        pass

    def __init__(self, filename=None):
        parser = ConfigParser.RawConfigParser()

        # Get the defaults (should include every option)
        parser.read(DEFAULT_RULESET_FILE)

        try:
            # Overwrite any specified options
            if filename != None and not isfile(filename):
                raise IOError
            if filename:
                parser.read(filename)

            # Read the options
            self._nr_stones = parser.getint("Rules", "nr_stones")
            self._nr_dice = parser.getint("Rules", "nr_dice")
            roll_values = parser.get("Rules", "roll_values")
            path_rows = parser.get("Rules", "path_rows")
            path_cols = parser.get("Rules", "path_cols")
            extra_turn_moves = parser.get("Rules", "extra_turn_moves")
            self._rosette_extra_turn = parser.getboolean("Rules",
                                                          "rosette_extra_turn")
            self._rosette_safe_square = parser.getboolean("Rules",
                                                           "rosette_safe_square")
            self._exact_roll_bearoff = parser.getboolean("Rules",
                                                          "exact_roll_bearoff")

            # Process the options
            self._roll_values = comma_separated_ints(roll_values)
            self._path_to_row = [None] + comma_separated_ints(path_rows)
            self._path_to_col = [None] + comma_separated_ints(path_cols)
            self._extra_turn_moves = comma_separated_ints(extra_turn_moves)

            # Sanity-check the options
            if len(self._roll_values) != self._nr_dice + 1:
                raise self.BadRuleSetError
            elif len(self._path_to_row) != len(self._path_to_col):
                raise self.BadRuleSetError
            
        except ConfigParser.Error:
            raise self.BadRuleSetError
        except ValueError:
            raise self.BadRuleSetError

    def nr_stones(self):
        return self._nr_stones

    def nr_dice(self):
        return self._nr_dice

    def roll_value(self, roll):
        return self._roll_values[roll]

    def path_to_row(self, player_no, path_pos):
        assert (player_no == 0 or player_no == 1)
        row = self._path_to_row[path_pos]
        if player_no == 0 or row == None:
            return row
        else: # player_no == 1
            return 2 - row

    def path_to_col(self, player_no, path_pos):
        # Player 1 = Player 0
        return self._path_to_col[path_pos]

    def path_length(self):
        return len(self._path_to_col) - 1

    def rosette_extra_turn(self):
        return self._rosette_extra_turn

    def rosette_safe_square(self):
        return self._rosette_safe_square

    def exact_roll_bearoff(self):
        return self._exact_roll_bearoff

    def extra_turn_moves(self):
        return self._extra_turn_moves

    def is_extra_turn_move(self, roll_value):
        return roll_value in self._extra_turn_moves



def comma_separated_ints(string):
    if string == "None":
        return []
    return [int(x) for x in filter(None, re.split("[,\s;]", string))]
