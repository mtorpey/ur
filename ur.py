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
        return (row >= 0 and row < width and col >= 0 and col < height and row != 4)

    cell_width = 3
    str = ""
    str += box[2]
    for col in range(width):
        str += box[0]*cell_width
        if is_on_board(0, col + 1):
            str += box[3]
        else:
            str += box[8]
    str += "\n"
    for row in range(height):
        str += box[1]
        for col in range(width):
            str += " "*cell_width
            str += box[1]
        str += "\n"
        if is_on_board(row + 1, col):
            str += box[6]
        else:
            str += box[4]
        for col in range(width):
            str += box[0]*cell_width
            if is_on_board(row, col + 1):
                if is_on_board(row + 1, col):
                    str += box[10]
                else: # last row
                    str += box[9]
            else: # last column
                if is_on_board(row + 1, col):
                    str += box[7]
                else: # last row
                    str += box[5]
        str += "\n"
    print str

    

print_board(8, 8)
