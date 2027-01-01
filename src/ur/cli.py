import sys
from time import sleep

from ur import rulesets
from ur.ai import AIPlayer
from ur.gamestate import *

ai_sleep = 1.0
stone_symbols = ["O", "X"]


def print_board(game_state):

    box = [
        "\u2500",  # -  0
        "\u2502",  # |  1
        "\u250c",  # r  2
        "\u2510",  # '| 3
        "\u2514",  # L  4
        "\u2518",  # J  5
        "\u251c",  # |- 6
        "\u2524",  # -| 7
        "\u252c",  # T  8
        "\u2534",  # _|_9
        "\u253c",  # + 10
    ]

    cell_chars = {0: stone_symbols[0], 1: stone_symbols[1], 2: " ", 3: " "}

    def cell_char(game_state, row, col):
        return cell_chars[game_state.get_space(row, col)]

    def is_on_board(row, col):
        return (
            row >= 0
            and row < height
            and col >= 0
            and col < width
            and (row == 1 or col < 4 or col > 5)
        )

    height = 3
    width = 8
    cell_width = 3
    lines = []

    # Draw the edges
    line = []
    line += "#"
    for col in range(width):
        if is_on_board(0, col):
            line += box[0] * cell_width
        else:
            line += " " * cell_width
        line += "#"
    lines.append(line)
    line = ""
    for row in range(height):
        if is_on_board(row, 0):
            line += box[1]
        else:
            line += " "
        for col in range(width):
            if game_state.is_rosette(row, col):
                line += "{" + cell_char(game_state, row, col) + "}"
            else:
                line += " " + cell_char(game_state, row, col) + " "
            if is_on_board(row, col) or is_on_board(row, col + 1):
                line += box[1]
            else:
                line += " "
        lines.append(line)
        line = ""
        line += "#"
        for col in range(width):
            if is_on_board(row, col) or is_on_board(row + 1, col):
                line += box[0] * cell_width
            else:
                line += " " * cell_width
            line += "#"
        lines.append(line)
        line = ""

    # Draw the corners
    for row in range(len(lines)):
        lines[row] = list(lines[row])
        for col in range(len(lines[row])):
            if lines[row][col] == "#":
                id = 0
                if not (row - 1 < 0 or lines[row - 1][col] == " "):
                    id += 8  # up
                if not (col + 1 >= len(lines[row]) or lines[row][col + 1] == " "):
                    id += 4  # right
                if not (row + 1 >= len(lines) or lines[row + 1][col] == " "):
                    id += 2  # down
                if not (col - 1 < 0 or lines[row][col - 1] == " "):
                    id += 1  # left
                # [up right down left] bit lineing
                corners = [
                    " ",
                    "A",
                    "A",
                    box[3],
                    "A",
                    box[0],
                    box[2],
                    box[8],
                    "A",
                    box[5],
                    box[1],
                    box[7],
                    box[4],
                    box[9],
                    box[6],
                    box[10],
                ]
                lines[row][col] = corners[id]

    # Add indicators
    lines[6][20] = cell_chars[0]
    lines[0][20] = cell_chars[1]

    # Add the stocks
    lines[5][18] = str(game_state.get_stock(0))
    lines[1][18] = str(game_state.get_stock(1))

    # Add the number home
    lines[5][22] = str(game_state.get_home(0))
    lines[1][22] = str(game_state.get_home(1))

    # Print the board
    print("")
    for line in lines:
        print("".join(line))
    print("")


def main():
    if len(sys.argv) > 1:
        ruleset = rulesets.from_filename(sys.argv[1])
    else:
        ruleset = rulesets.default_ruleset()

    try:
        game_state = GameState(ruleset)
    except IOError:
        print("File not found: " + ruleset)
        sys.exit()
    except rulesets.BadRuleSetError:
        print("Bad ruleset: " + ruleset)
        sys.exit()

    nr_players = None
    while nr_players not in [0, 1, 2]:
        print("How many players? [0/1/2]:")
        line = sys.stdin.readline().rstrip()
        if line in ["q", "x", "quit", "exit"]:
            sys.exit()
        try:
            nr_players = int(line)
        except ValueError:
            continue

    ai_players = []
    descriptions = []
    for i in [0, 1]:
        if i < nr_players:
            ai_players.append(None)
            descriptions.append(stone_symbols[i] + " (human)")
        else:
            ai_players.append(AIPlayer())
            descriptions.append(stone_symbols[i] + " (AI)")

    while not game_state.is_game_finished():
        print_board(game_state)
        player_no = game_state.get_current_player()
        legal_moves = game_state.get_legal_moves()
        print(
            "{} rolls a {} and must move {} {}:".format(
                descriptions[player_no],
                game_state.get_current_roll(),
                game_state.get_current_roll_value(),
                legal_moves,
            )
        )
        if ai_players[player_no]:
            # AI turn
            sleep(ai_sleep)
            x = ai_players[player_no].get_move(game_state)
            print(descriptions[player_no] + " chooses " + str(x) + "...")
            game_state.send_move(x)
        else:
            try:
                line = sys.stdin.readline().rstrip()
                if line in ["q", "x", "quit", "exit"]:
                    sys.exit()
                elif not legal_moves:
                    x = None
                elif line == "":
                    x = legal_moves[0]
                else:
                    x = int(line)
                game_state.send_move(x)
            except ValueError:
                print("Not a valid number.")
            except IllegalMoveError:
                print("Illegal move.")

    print_board(game_state)
    print(descriptions[game_state.get_winner()] + " WINS!")
