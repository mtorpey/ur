import sys

from gamestate import *

stone_symbols = ['O', 'X']

def print_board(game_state):

    box = [
        u'\u2500', # -  0
        u'\u2502', # |  1
        u'\u250C', # r  2
        u'\u2510', # '| 3
        u'\u2514', # L  4
        u'\u2518', # J  5
        u'\u251C', # |- 6
        u'\u2524', # -| 7
        u'\u252C', # T  8
        u'\u2534', # _|_9
        u'\u253C'  # + 10
    ]

    cell_chars = {0:stone_symbols[0], 1:stone_symbols[1], 2:' ', 3:' '}

    def cell_char(game_state, row, col):
        return cell_chars[game_state.get_space(row, col)]


    def is_on_board(row, col):
        return (row >= 0 and row < height and
                col >= 0 and col < width and
                (row == 1 or col < 4 or col > 5))

    height = 3
    width = 8
    cell_width = 3
    lines = []

    # Draw the edges
    line = []
    line += "#"
    for col in range(width):
        if is_on_board(0, col):
            line += box[0]*cell_width
        else:
            line += " "*cell_width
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
                line += box[0]*cell_width
            else:
                line += " "*cell_width
            line += "#"
        lines.append(line)
        line = ""

    # Draw the corners
    for row in range(len(lines)):
        lines[row] = list(lines[row])
        for col in range(len(lines[row])):
            if lines[row][col] == '#':
                id = 0;
                if not (row-1 < 0 or lines[row-1][col] == " "): # up
                    id += 8
                if not (col+1 >= len(lines[row]) or lines[row][col+1] == " "): # right
                    id += 4
                if not (row+1 >= len(lines) or lines[row+1][col] == " "): # down
                    id += 2
                if not (col-1 < 0 or lines[row][col-1] == " "): # left
                    id += 1
                # [up right down left] bit lineing
                corners = [" ", "A", "A", box[3], "A", box[0], box[2], box[8],
                           "A", box[5], box[1], box[7], box[4], box[9], box[6],
                           box[10]];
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
    for line in lines:
        print "".join(line)

game_state = GameState()
print_board(game_state)

while not game_state.is_game_finished():
    legal_moves = game_state.get_legal_moves()
    print stone_symbols[game_state.get_current_player()] + " rolls a " + \
        str(game_state.get_current_roll()) + " " + str(legal_moves) + ":"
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
        print "Not a valid number."
    except IllegalMoveError:
        print "Illegal move."
    print_board(game_state)

print stone_symbols[game_state.get_winner()] + " WINS!"
