import configparser
from collections.abc import Iterable
from importlib import resources
import re
import sys
import textwrap
from pathlib import Path
from importlib.resources.abc import Traversable

RULESETS_DIR = resources.files() / "rulesets"
DEFAULT_RULESET = RULESETS_DIR / "default.ruleset"


class RuleSet:
    def __init__(self, path: Traversable):
        parser = configparser.ConfigParser()

        # Get the defaults (should include every option)
        parser.read_string(DEFAULT_RULESET.read_text())

        try:
            # Overwrite any specified options
            parser.read_string(path.read_text())

            # Read the metadata
            self.name = parser.get("Main", "name")
            self._description = parser.get("Main", "description")
            self._url = parser.get("Main", "url")

            # Read the options
            self._nr_stones = parser.getint("Rules", "nr_stones")
            self._nr_dice = parser.getint("Rules", "nr_dice")
            roll_values = parser.get("Rules", "roll_values")
            path_rows = parser.get("Rules", "path_rows")
            path_cols = parser.get("Rules", "path_cols")
            extra_turn_moves = parser.get("Rules", "extra_turn_moves")
            self._rosette_extra_turn = parser.getboolean("Rules", "rosette_extra_turn")
            self._rosette_safe_square = parser.getboolean(
                "Rules", "rosette_safe_square"
            )
            self._exact_roll_bearoff = parser.getboolean("Rules", "exact_roll_bearoff")

            # Process the options
            self._roll_values = comma_separated_ints(roll_values)
            self._path_to_row = [None] + comma_separated_ints(path_rows)
            self._path_to_col = [None] + comma_separated_ints(path_cols)
            self._extra_turn_moves = comma_separated_ints(extra_turn_moves)

            # Sanity-check the options
            if len(self._roll_values) != self._nr_dice + 1:
                raise BadRuleSetError
            elif len(self._path_to_row) != len(self._path_to_col):
                raise BadRuleSetError

        except configparser.Error:
            raise BadRuleSetError
        except ValueError:
            raise BadRuleSetError

    def nr_stones(self):
        return self._nr_stones

    def nr_dice(self):
        return self._nr_dice

    def roll_value(self, roll):
        return self._roll_values[roll]

    def path_to_row(self, player_no, path_pos):
        assert player_no == 0 or player_no == 1
        row = self._path_to_row[path_pos]
        if player_no == 0 or row is None:
            return row
        else:  # player_no == 1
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

    def rules_explanation(self):
        """Returns a full description of the rules of this ruleset."""
        str = f"""ROYAL GAME OF UR

An ancient game for 2 players

Move each of your stones around the board from the start to the end, and remove
them all safely before your opponent does the same.  Land on their stones to
send them back to the start, but don't let them land on yours!

Each player has {self.nr_stones()} stones, which begin at the side of the board
in that player's "supply".  One player has the black stones, and the other has
the white stones.  Players take it in turns to roll the {self.nr_dice()} dice
and move according to how many white dots are pointing upwards.  Each die has a
50% chance of landing with a dot facing up, so you might roll any number from 0
to {self.nr_dice()}.

After you roll on your turn, pick one of your own stones, either on the board
or in your supply, and move it {self._describe_rolls()} You must follow the
path shown on the board now, while your opponent follows the mirror image path,
which sometimes overlaps with yours.

If a stone moves past the end of this path, it moves off the board, and has
completed its journey.  The first player to "bear off" all {self.nr_stones()}
of their stones in this way is the winner.
"""
        if self.exact_roll_bearoff():
            str += """
You must roll the exact number required in order to bear off a stone; that is,
the number that takes the stone one space past the end of the path shown.
"""
        str += """
Two stones may not share a space.  If you move onto a space occupied by an
opponent's stone, you remove their stone from the board, and return it to their
supply.  You may not move a stone onto a space occupied by another one of your
own stones.

If you cannot make a legal move with your roll, you lose your turn.
"""
        if self.rosette_extra_turn():
            str += """
If you move a stone onto a rosette, you get another turn straight away.
"""
        if self.rosette_safe_square():
            str += """
A stone that lies on a rosette is "safe": other stones cannot land on it.
"""

        return "\n\n".join([textwrap.fill(s, width=10000) for s in str.split("\n\n")])

    def _describe_rolls(self):
        """Describe how the dice rolls correspond to movement.

        Complete the sentence "pick one of your own stones, and move it ".

        """

        # Find all the rolls where you don't move the same number
        rv = self._roll_values
        exceptions = [i for i in range(len(rv)) if i != rv[i]]

        if len(exceptions) == 0:
            s = "a number of spaces equal to the number you rolled."
        elif len(exceptions) == 1:
            i = exceptions[0]
            s = (
                "a number of spaces equal to the number you rolled,\n"
                + f"except if you rolled a {i} (in which case move {rv[i]})"
                + "."
            )
        else:
            moves = [f"if you roll {i}, move {rv[i]}" for i in range(len(rv))]
            s = "according to the following rule:\n" + "; ".join(moves) + "."

        # Moves that get you an extra turn
        extra = [str(i) for i in range(len(rv)) if rv[i] in self.extra_turn_moves()]
        if extra != []:
            s += "  If you rolled a "
            if len(extra) > 2:
                s += ", ".join(extra[:-2]) + ", "
            if len(extra) > 0:
                s += " or ".join(extra[-2:])  # TODO: broken
            s += ", you get another turn!"

        return s


class BadRuleSetError(Exception):
    pass


def comma_separated_ints(string):
    if string == "None":
        return []
    return [int(x) for x in filter(None, re.split("[,\\s;]", string))]


# TODO: cache
def builtin_rulesets() -> dict[str, RuleSet]:
    builtin_rulesets = [RuleSet(path) for path in RULESETS_DIR.iterdir()]
    return {r.name: r for r in builtin_rulesets}


def builtin_ruleset_names() -> Iterable[str]:
    return builtin_rulesets().keys()


def builtin_ruleset_by_name(name: str) -> RuleSet:
    return builtin_rulesets()[name]


def default_ruleset() -> RuleSet:
    return builtin_ruleset_by_name("Default")


def from_filename(filename: str) -> RuleSet:
    # Be generous with accepting filename format: literal path, or provided in package
    paths = [
        p
        for p in [
            Path(filename),
            RULESETS_DIR / filename,
            RULESETS_DIR / (filename + ".ruleset"),
        ]
        if p.is_file()
    ]
    if len(paths) == 0:
        raise FileNotFoundError
    else:
        path = paths[0]
    return RuleSet(path)
