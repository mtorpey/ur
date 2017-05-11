def print_board(height, width):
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

    def is_on_board(row, col):
        return (row >= 0 and row < height and
                col >= 0 and col < width and
                (row == 1 or col < 4 or col > 5))

    cell_width = 3
    strs = []

    # Draw the edges
    str = []
    str += "#"
    for col in range(width):
        if is_on_board(0, col):
            str += box[0]*cell_width
        else:
            str += " "*cell_width
        str += "#"
    strs.append(str)
    str = ""
    for row in range(height):
        if is_on_board(row, 0):
            str += box[1]
        else:
            str += " "
        for col in range(width):
            str += " "*cell_width
            if is_on_board(row, col) or is_on_board(row, col + 1):
                str += box[1]
            else:
                str += " "
        strs.append(str)
        str = ""
        str += "#"
        for col in range(width):
            if is_on_board(row, col) or is_on_board(row + 1, col):
                str += box[0]*cell_width
            else:
                str += " "*cell_width
            str += "#"
        strs.append(str)
        str = ""

    # Draw the corners
    for row in range(len(strs)):
        strs[row] = list(strs[row])
        for col in range(len(strs[row])):
            if strs[row][col] == '#':
                id = 0;
                if not (row-1 < 0 or strs[row-1][col] == " "): # up
                    id += 8
                if not (col+1 >= len(strs[row]) or strs[row][col+1] == " "): # right
                    id += 4
                if not (row+1 >= len(strs) or strs[row+1][col] == " "): # down
                    id += 2
                if not (col-1 < 0 or strs[row][col-1] == " "): # left
                    id += 1
                # [up right down left] bit string
                corners = [" ", "A", "A", box[3], "A", box[0], box[2], box[8],
                           "A", box[5], box[1], box[7], box[4], box[9], box[6],
                           box[10]];
                strs[row][col] = corners[id]

    # Print the board
    for str in strs:
        print "".join(str)

    

print_board(3, 8)
