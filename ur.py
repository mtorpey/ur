from gamestate import GameState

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

    cell_chars = {0:'O', 1:'X', 2:' ', 3:' '}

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

    # Print a blank line
    print ""

game_state = GameState(nr_stones = 7)

print_board(game_state)
game_state.bear_on(0, 3)
game_state.bear_on(1, 2)

for i in range(6):
    game_state.move(0, 3 + i*2, 2)
    print_board(game_state)

for i in range(5):
    game_state.move(1, 2 + i*3, 3)
    print_board(game_state)

print "Error, invalid type!"
game_state.send_move("hello")
print "No move"
game_state.send_move(None)
print "Error, path_pos out of range!"
game_state.send_move(20)
print "Bear on"
game_state.send_move(0)
print "Move stone in position 3"
game_state.send_move(3)
