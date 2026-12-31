import sys

from math import sqrt, pi, sin, cos
from ur.ai import AIPlayer
from ur.gamestate import GameState
from ur.rulesets import DEFAULT_RULESET, RULESETS_DIR, RuleSet
from ur import rulesets
from tkinter import Tk, Canvas, Frame, Button, BOTH
from tkinter import IntVar, StringVar, OptionMenu, Radiobutton, Label, TclError
from tkinter import Text, Scrollbar, END, WORD
from tkinter import TOP, LEFT, RIGHT, NW, S, Y
from random import uniform

def sign(x):
   return 1 if x>0 else 0 if x == 0 else -1

class UrUI(Frame):
    def __init__(self, parent, ruleset: RuleSet):
        self._parent = parent
        self._game_state = GameState(ruleset)
        self._ruleset = self._game_state.get_ruleset()
        Frame.__init__(self, parent)

        self._has_rolled = False

        self._side = 150
        self._margin = self._side / 4
        self._width = (self._margin * 2 +
                       self._side * self._game_state.get_width())
        self._height = (self._margin * 3 + self._side +
                        self._side * self._game_state.get_height())
        self._x_indent = 0
        self._line_width = self._side / 20

        self._row, self._col = -1, -1
        self._stock_row, self._stock_col = [2, 0], [4, 4]
        self._goal_row, self._goal_col = [2, 0], [5, 5]

        self._print_string = ""
        self._opts_ui = None
        self._rules_ui = None
        self._showing_path = False

        self._nrplayers = 2
        self._initAI()

        self.__initUI()
        parent.geometry("%dx%d" % (self._width, self._height))
        parent.protocol("WM_DELETE_WINDOW", self.on_closing)

        self._delay = 1000

    def on_closing(self):
        if self._opts_ui is not None:
            self._opts_ui.on_closing()
        if self._rules_ui is not None:
            self._rules_ui.on_closing()
        self._parent.destroy()

    def __initUI(self):
        self._parent.title("Royal Game of Ur")
        self.pack(fill=BOTH, expand=1)
        self.canvas = Canvas(self,
                             width=self._width,
                             height=self._height,
                             highlightthickness=0)

        self.canvas.pack(fill=BOTH, side=TOP, expand=1)

        self.canvas.grid_rowconfigure(0, weight=1)
        self.canvas.grid_columnconfigure(0, weight=1)
        self.canvas.grid_columnconfigure(4, weight=1)

        self._roll_button = Button(self.canvas,
                                   text="Roll",
                                   font=("Arial", int(self._margin)),
                                   height=2,
                                   width=10,
                                   borderwidth=self._line_width / 2,
                                   command=self.__roll_button_clicked)
        self._roll_button.grid(row=1, column=1, sticky=S)

        self._opts_button = Button(self.canvas,
                                   text="Options",
                                   font=("Arial", int(self._margin)),
                                   height=2,
                                   width=10,
                                   borderwidth=self._line_width / 2,
                                   command=self.__opts_button_clicked)
        self._opts_button.grid(row=1, column=2, sticky=S)

        self._rules_button = Button(self.canvas,
                                    text="Rules",
                                    font=("Arial", int(self._margin)),
                                    height=2,
                                    width=10,
                                    borderwidth=self._line_width / 2,
                                    command=self.__rules_button_clicked)
        self._rules_button.grid(row=1, column=3, sticky=S)

        self.__draw_game()

        self.bind("<Configure>", self.__window_resized)

        self.canvas.bind("<Button-1>", self.__cell_clicked)
        self.canvas.bind("<Key>", self.__key_pressed)

    def _initAI(self):
        colors = ["Black", "White"]
        self._ai_players = []
        self._player_descriptions = []
        for i in [0, 1]:
            if i < self._nrplayers:
                self._ai_players.append(None)
                self._player_descriptions.append(colors[i] + " (human)")
            else:
                self._ai_players.append(AIPlayer())
                self._player_descriptions.append(colors[i] + " (AI)")
        # Start
        if self._ai_players[self._game_state.get_current_player()]:
            self.__print(". . .")
            self.after(self._delay, self.__roll)

    def _new_game(self):
        self._game_state = GameState(self._ruleset)
        self._has_rolled = False
        self.__draw_game()
        self.canvas.delete("dice")
        self._initAI()
        self._roll_button.config(text="Roll",
                                 command=self.__roll_button_clicked)
        self.__print("")

    def __draw_board(self):
        self.canvas.delete("board")
        self.canvas.delete("path")
        w = self._line_width
        line = "black"
        fill = "dark khaki"
        for row in range(self._game_state.get_height()):
            for col in range(self._game_state.get_width()):
                if self._game_state.is_on_board(row, col):
                    x0 = self._margin + self._side * col + self._x_indent
                    y0 = self._margin + self._side * row
                    x1 = x0 + self._side
                    y1 = y0 + self._side
                    self.canvas.create_rectangle(x0, y0, x1, y1,
                                                 width=w,
                                                 outline=line,
                                                 fill=fill,
                                                 tags="board")
                    if self._game_state.is_rosette(row, col):
                        self.__draw_rosette(x0+w/2, y0+w/2, x1-w/2, y1-w/2)
        if self._showing_path:
            self.__draw_path()

    def __draw_rosette(self, x0, y0, x1, y1):
        col1 = "dark red"
        col2 = "dark blue"
        line = "black"
        w = self._line_width / 3
        xc = (x0 + x1) / 2
        yc = (y0 + y1) / 2
        d = (x1 - x0) / (2 + sqrt(2))  # dist from corner to rosette point
        D = d / sqrt(2)                # horizontal component of d
        paths = [[xc, yc, xc,   yc-d, x1-d, y0,   xc+D, yc-D, col1],
                 [xc, yc, xc+d, yc,   x1,   y1-d, xc+D, yc+D, col1],
                 [xc, yc, xc,   yc+d, x0+d, y1,   xc-D, yc+D, col1],
                 [xc, yc, xc-d, yc,   x0,   y0+d, xc-D, yc-D, col1],
                 [xc, yc, xc,   yc-d, x0+d, y0,   xc-D, yc-D, col2],
                 [xc, yc, xc+d, yc,   x1,   y0+d, xc+D, yc-D, col2],
                 [xc, yc, xc,   yc+d, x1-d, y1,   xc+D, yc+D, col2],
                 [xc, yc, xc-d, yc,   x0,   y1-d, xc-D, yc+D, col2]]
        for p in paths:
            self.canvas.create_polygon(p[0], p[1], p[2], p[3],
                                       p[4], p[5], p[6], p[7],
                                       fill=p[8], width=w,
                                       outline=line, tags="board")
        rad = (x1 - x0) / 7
        self.canvas.create_oval(xc-rad, yc-rad, xc+rad, yc+rad,
                                width=w, fill=col1, outline=line, tags="board")

    def __draw_dice(self):
        self.canvas.delete("dice")

        face = "black"
        tip = "white"
        line = "dark gray"
        side = self._side / 3
        w = side / 50

        player = self._game_state.get_current_player()
        die_values = self._game_state.get_die_values()

        bx0 = (self._margin + self._side * 5
               + self._line_width * 3/4 + self._x_indent)
        by0 = (self._margin + self._side * (1-player) * 2
               + self._line_width * 3/4)
        bx1 = (self._margin + self._side * 6
               - self._line_width * 3/4 + self._x_indent)
        by1 = (self._margin + self._side * (1-player) * 2
               + self._side - self._line_width * 3/4)

        adjustment_limit = 1000

        # Initial placements
        x0 = []
        x1 = []
        x2 = []
        y0 = []
        y1 = []
        y2 = []
        for i in range(len(die_values)):
            value = die_values[i]
            x0.append(uniform(bx0, bx1))
            y0.append(uniform(by0, by1))
            angle1 = uniform(0, 2*pi)
            angle2 = angle1 + pi/3
            x1.append(x0[i] + cos(angle1) * side)
            y1.append(y0[i] + sin(angle1) * side)
            x2.append(x0[i] + cos(angle2) * side)
            y2.append(y0[i] + sin(angle2) * side)

        # Adjustments
        moved = True
        nr_adjustments = -1
        while moved and nr_adjustments < adjustment_limit:
            nr_adjustments += 1
            moved = False
            for i in range(len(die_values)):
                diff = uniform(side/10, side)
                for x, y in (x0, y0), (x1, y1), (x2, y2):
                    if x[i] < bx0:
                        x0[i] += diff
                        x1[i] += diff
                        x2[i] += diff
                        moved = True
                    elif x[i] > bx1:
                        x0[i] -= diff
                        x1[i] -= diff
                        x2[i] -= diff
                        moved = True
                    if y[i] < by0:
                        y0[i] += diff
                        y1[i] += diff
                        y2[i] += diff
                        moved = True
                    elif y[i] > by1:
                        y0[i] -= diff
                        y1[i] -= diff
                        y2[i] -= diff
                        moved = True
                for j in range(len(die_values)):
                    if j == i:
                        continue
                    for (xa, ya, xb, yb) in [(x0[i], y0[i], x1[i], y1[i]),
                                             (x1[i], y1[i], x2[i], y2[i]),
                                             (x2[i], y2[i], x0[i], y0[i])]:
                        for (xc, yc, xd, yd) in [(x0[j], y0[j], x1[j], y1[j]),
                                                 (x1[j], y1[j], x2[j], y2[j]),
                                                 (x2[j], y2[j], x0[j], y0[j])]:
                            # does (a,b) intersect (c,d)?
                            grad_ab = (yb-ya)/(xb-xa)
                            grad_cd = (yd-yc)/(xd-xc)
                            if grad_ab == grad_cd:
                                continue
                            const_ab = ya - grad_ab*xa
                            const_cd = yc - grad_cd*xc
                            int_x = (const_cd - const_ab) / (grad_ab - grad_cd)
                            if (min(xa, xb) < int_x < max(xa, xb)
                                    and min(xc, xd) < int_x < max(xc, xd)):
                                diff = uniform(-side, side)
                                x0[i] += diff
                                x1[i] += diff
                                x2[i] += diff
                                diff = uniform(-side, side)
                                y0[i] += diff
                                y1[i] += diff
                                y2[i] += diff
                                moved = True

        # Draw
        n = 2.5  # inverse size of spot
        for i in range(len(die_values)):
            xm = (x0[i] + x1[i] + x2[i]) / 3
            ym = (y0[i] + y1[i] + y2[i]) / 3 - (side/5)  # perspective
            self.canvas.create_polygon(x0[i], y0[i],
                                       x1[i], y1[i],
                                       x2[i], y2[i],
                                       width=w,
                                       fill=face,
                                       outline=line,
                                       tags="dice")
            # Side tip #1
            self.canvas.create_polygon(x0[i], y0[i],
                                       (n*x0[i] + x1[i]) / (n + 1),
                                       (n*y0[i] + y1[i]) / (n + 1),
                                       (n*x0[i] + xm) / (n + 1),
                                       (n*y0[i] + ym) / (n + 1),
                                       (n*x0[i] + x2[i]) / (n + 1),
                                       (n*y0[i] + y2[i]) / (n + 1),
                                       width=0,
                                       fill=tip,
                                       outline=tip,
                                       tags="dice")
            if die_values[i] == 1:
                # Top tip
                self.canvas.create_polygon((n*xm + x0[i]) / (n + 1),
                                           (n*ym + y0[i]) / (n + 1),
                                           (n*xm + x1[i]) / (n + 1),
                                           (n*ym + y1[i]) / (n + 1),
                                           (n*xm + x2[i]) / (n + 1),
                                           (n*ym + y2[i]) / (n + 1),
                                           width=0,
                                           fill=tip,
                                           outline=tip,
                                           tags="dice")
            else:
                # Side tip #2
                self.canvas.create_polygon(x1[i], y1[i],
                                           (n*x1[i] + x0[i]) / (n + 1),
                                           (n*y1[i] + y0[i]) / (n + 1),
                                           (n*x1[i] + xm) / (n + 1),
                                           (n*y1[i] + ym) / (n + 1),
                                           (n*x1[i] + x2[i]) / (n + 1),
                                           (n*y1[i] + y2[i]) / (n + 1),
                                           width=0,
                                           fill=tip,
                                           outline=tip,
                                           tags="dice")

            # Grey outline
            self.canvas.create_line(x0[i], y0[i], xm, ym,
                                    x1[i], y1[i], xm, ym,
                                    x2[i], y2[i],
                                    x0[i], y0[i],
                                    x1[i], y1[i],
                                    x2[i], y2[i],
                                    width=w,
                                    fill=line,
                                    tags="dice")

    def __draw_stone(self, row, col, player_no, y_offset=0):
        color = ["black", "white"][player_no]
        dot_color = ["white", "black"][player_no]
        stone_width = self._side / 2
        dot_width = stone_width / 6
        w = self._line_width / 3
        x0 = (self._margin + self._side * col
              + (self._side - stone_width) / 2 + self._x_indent)
        y0 = (self._margin + self._side * row
              + (self._side - stone_width) / 2 + y_offset)
        x1 = x0 + stone_width
        y1 = y0 + stone_width
        self.canvas.create_oval(x0, y0, x1, y1, width=w, fill=color,
                                outline=dot_color, tags="stones")
        u = stone_width / 5
        xc, yc = (x0+x1)/2, (y0+y1)/2
        for dx in [-u, +u]:
            for dy in [-u, +u]:
                x, y = xc + dx - dot_width/2, yc + dy - dot_width/2
                self.canvas.create_oval(x, y, x + dot_width, y + dot_width,
                                        fill=dot_color,
                                        width=0,
                                        tags="stones")
        x, y = xc - dot_width/2, yc - dot_width/2
        self.canvas.create_oval(x, y, x + dot_width, y + dot_width,
                                fill=dot_color,
                                width=0,
                                tags="stones")

    def __draw_game(self):
        self.__draw_board()
        self.__draw_highlights()

        self.canvas.delete("stones")

        # Stones on the board
        for row in range(self._game_state.get_height()):
            for col in range(self._game_state.get_width()):
                if self._game_state.is_on_board(row, col):
                    space = self._game_state.get_space(row, col)
                    if space == 0 or space == 1:
                        self.__draw_stone(row, col, space)

        # Stock stones
        for player in [0, 1]:
            nr_stones = self._game_state.get_stock(player)
            for i in range(nr_stones):
                self.__draw_stone(self._stock_row[player],
                                  self._stock_col[player],
                                  player,
                                  - self._side * (i-nr_stones/2.0) / 16)

    def __draw_path(self):
        self.canvas.delete("path")
        ruleset = self._game_state._ruleset
        player = 0
        w = self._side / 15
        col = "white"

        # path on the grid
        gpath = []
        gpath.append((self._stock_col[player], self._stock_row[player]))
        for i in range(ruleset.path_length()):
            gx = ruleset.path_to_col(player, i+1)
            gy = ruleset.path_to_row(player, i+1)
            gpath.append((gx, gy))
        gpath.append((self._goal_col[player], self._goal_row[player]))

        # path on the canvas
        path = []
        for gx, gy in gpath:
            xc = self._margin + self._side * (gx+1/2) + self._x_indent
            yc = self._margin + self._side * (gy+1/2)
            path.append((xc, yc))

        for opt in [{"col": "black", "w": self._side/8},
                    {"col": "white", "w": self._side/15}]:
            col = opt["col"]
            w = opt["w"]

            # start and end
            for i in [0, -1]:
                xc, yc = path[i]
                rad = w/2 + self._side / 15
                self.canvas.create_oval(xc-rad, yc-rad, xc+rad, yc+rad,
                                        width=0, fill=col, tags="path")

            # create_line
            args = []
            for i in range(len(path)):
                x, y = path[i]
                args.append(x)
                args.append(y)
            self.canvas.create_line(args, width=w, fill=col, tags="path")

            # arrowheads
            d = self._side/8 + (w/2)/sqrt(2)
            for i in range(len(path)-1):
                x0, y0 = path[i]
                x1, y1 = path[i+1]
                xc = (x1*6 + x0*4) / 10
                yc = (y1*6 + y0*4) / 10
                xl = xc - d * sign(x1 - x0) - d * sign(y1 - y0)
                yl = yc - d * sign(y1 - y0) - d * sign(x1 - x0)
                xr = xc - d * sign(x1 - x0) + d * sign(y1 - y0)
                yr = yc - d * sign(y1 - y0) + d * sign(x1 - x0)
                self.canvas.create_line(xl, yl, xc, yc, xr, yr,
                                        width=w, fill=col, tags="path")

    def __cell_clicked(self, event):
        if (self._game_state.is_game_finished() or
            self._ai_players[self._game_state.get_current_player()] or
                not self._has_rolled):
            return
        x, y = event.x - self._x_indent, event.y
        if (self._margin < x < self._width - self._margin and
                self._margin < y < self._height - self._margin):
            self.canvas.focus_set()

            row = int((y - self._margin) / self._side)
            col = int((x - self._margin) / self._side)

            player_no = self._game_state.get_current_player()
            roll = self._game_state.get_current_roll_value()
            pos = self._game_state.get_path_pos(player_no, row, col)

            if (row, col) == (self._row, self._col):
                # Deselect this space
                self._row, self._col = -1, -1
            elif ((pos is not None and self._game_state.is_legal_move(pos)) or
                  ((row, col) == (self._stock_row[player_no],
                                  self._stock_col[player_no]) and
                   self._game_state.is_legal_move(0))):
                # Select this space
                self._row, self._col = row, col
            elif (self._row, self._col) == (self._stock_row[player_no],
                                            self._stock_col[player_no]):
                if pos == roll:
                    assert(self._game_state.is_legal_move(0))
                    self.__make_move(0)
            elif (row, col) == (self._goal_row[player_no],
                                self._goal_col[player_no]):
                assert(pos is None)
                if (self._row, self._col) != (-1, -1):
                    from_pos = self._game_state.get_path_pos(player_no,
                                                             self._row,
                                                             self._col)
                    assert(self._game_state.is_legal_move(from_pos))
                    if from_pos + roll > self._game_state.get_path_length():
                        self.__make_move(from_pos)
            elif (self._row, self._col) != (-1, -1):
                # Move to this space
                from_pos = self._game_state.get_path_pos(player_no,
                                                         self._row, self._col)
                if from_pos is not None and pos == from_pos + roll:
                    self.__make_move(from_pos)

        self.__draw_highlights()

    def __make_move(self, path_pos):
        self._game_state.send_move(path_pos)
        self._row, self._col = -1, -1
        self._has_rolled = False
        self.__draw_game()
        self.__print("")
        self.canvas.delete("dice")
        if self._ai_players[self._game_state.get_current_player()]:
            self.__print(". . .")
            self.after(self._delay, self.__roll)
        self.__draw_highlights()
        if self._game_state.is_game_finished():
            self.__roll()

    def __ai_play(self):
        player = self._game_state.get_current_player()
        if self._ai_players[player] is None:
            self.__roll()  # Changed options since last move
            return
        x = self._ai_players[player].get_move(self._game_state)
        self.__make_move(x)

    def __draw_highlights(self):
        self.canvas.delete("highlights")
        player_no = self._game_state.get_current_player()
        if self._ai_players[player_no] or not self._has_rolled:
            return
        if (self._row, self._col) == (-1, -1):
            for pos in self._game_state.get_legal_moves():
                if pos == 0:
                    (row, col) = (self._stock_row[player_no],
                                  self._stock_col[player_no])
                else:
                    row, col = self._game_state.path_coords(player_no, pos)
                self.__highlight_box(row, col, "#0a0")
        else:
            self.__highlight_box(self._row, self._col, "red")
            pos = self._game_state.get_path_pos(player_no,
                                                self._row,
                                                self._col)
            if pos is None:
                pos = 0
            target_pos = pos + self._game_state.get_current_roll_value()
            if target_pos <= self._game_state.get_path_length():
                row, col = self._game_state.path_coords(player_no, target_pos)
            else:
                row, col = self._goal_row[player_no], self._goal_col[player_no]
            self.__highlight_box(row, col, "#0a0")

    def __highlight_box(self, row, col, color):
        x0 = self._margin + col * self._side + 1 + self._x_indent
        y0 = self._margin + row * self._side + 1
        x1 = self._margin + (col + 1) * self._side - 1 + self._x_indent
        y1 = self._margin + (row + 1) * self._side - 1
        self.canvas.create_rectangle(x0, y0, x1, y1,
                                     width=self._line_width * 1.5,
                                     outline=color,
                                     tags="highlights")

    def __key_pressed(self, event):
        if self._game_state.is_game_finished():
            return
        if event.char in [" ", "r", "R"]:
            self.__roll_button_clicked()

    def __window_resized(self, event):
        # print('Window resized: ', str(event.width), 'x', str(event.height))
        # print('_side =', str(self._side))
        self._side = min(int(round(event.width /
                                   (self._game_state.get_width() + 0.5))),
                         int(round(event.height /
                                   (self._game_state.get_height() + 1.75))))
        # TODO: don't duplicate the code below
        self._margin = self._side / 4
        self._width = (self._margin * 2 +
                       self._side * self._game_state.get_width())
        self._height = (self._margin * 2 +
                        self._side * self._game_state.get_height())
        self._x_indent = (event.width - self._width) / 2
        self._line_width = self._side / 20
        self.__draw_game()
        if self._has_rolled:
            self.__draw_dice()
        self.__print()
        self._roll_button.config(font=("Arial", int(self._margin)),
                                 borderwidth=self._line_width / 2)
        self._opts_button.config(font=("Arial", int(self._margin)),
                                 borderwidth=self._line_width / 2)
        self._rules_button.config(font=("Arial", int(self._margin)),
                                  borderwidth=self._line_width / 2)

    def __opts_button_clicked(self):
        if self._opts_ui is not None:
            self._opts_ui.on_closing()

        # Make new opts window
        opts_window = Tk()
        self._opts_ui = OptsUI(opts_window, self)
        opts_window.mainloop()

    def __rules_button_clicked(self):
        if self._rules_ui is not None:
            self._rules_ui.on_closing()

        self._showing_path = True
        self.__draw_game()

        # Make new rules window
        rules_window = Tk()
        self._rules_ui = RulesUI(rules_window, self, self._game_state._ruleset)
        rules_window.mainloop()

    def __roll_button_clicked(self):
        if (self._game_state.is_game_finished() or
            self._ai_players[self._game_state.get_current_player()] or
                self._has_rolled):
            return
        self.__roll()

    def __roll(self):
        self._has_rolled = True
        if self._game_state.is_game_finished():
            winner = self._player_descriptions[self._game_state.get_winner()]
            self.__print("Game over! " + winner + " wins!")
            self._roll_button.config(text="New game",
                                     command=self._new_game)
            return

        player = self._game_state.get_current_player()
        val = self._game_state.get_current_roll_value()

        self.__draw_dice()

        text = self._player_descriptions[player] + " must move " + str(val)
        self.__print(text)

        if self._ai_players[player]:
            self.__draw_game()
            self.after(self._delay // 10, self.__ai_play)
        elif val == 0 or not self._game_state.get_legal_moves():
            self.after(self._delay, self.__make_move, None)

        self.__draw_highlights()

    def __print(self, string=None):
        self.canvas.delete("roll")
        if string is None:
            string = self._print_string
        self._print_string = string
        x = self._width / 2 + self._x_indent
        y = self._height
        self.canvas.create_text(x, y, text=string, tags="roll", fill="black",
                                font=("Arial", int(self._margin / 2)))


class OptsUI(Frame):
    def __init__(self, parent, urui):
        self._parent = parent
        self._urui = urui
        Frame.__init__(self, parent)
        self.__initUI()
        #self._width = 300
        #self._height = 300
        #parent.geometry("%dx%d" % (self._width, self._height))
        parent.protocol("WM_DELETE_WINDOW", self.on_closing)

    def __initUI(self):
        self._parent.title("Options")
        self.pack(fill=BOTH, expand=1)
        self.bind("<Configure>", self.__window_resized)

        # Number of players buttons
        self._nrplayers = IntVar(self)
        self._nrplayers.set(self._urui._nrplayers)
        button_labels = ['0 players (AI vs AI)',
                         '1 player (human vs AI)',
                         '2 players (human vs human)']
        for i in range(3):
            rb = Radiobutton(self,
                             text=button_labels[i],
                             variable=self._nrplayers,
                             command=lambda: self._update_options(),
                             value=i)
            rb.grid(row=i, column=0, sticky=NW)

        # Rulesets
        ruleset_var = StringVar(self)
        choices = rulesets.builtin_ruleset_names()
        ruleset_name = self._urui._ruleset.name
        ruleset_var.set(ruleset_name)  # set the default option
        popupMenu = OptionMenu(self, ruleset_var, *choices)
        Label(self, text="Ruleset").grid(row=3, column=0)
        popupMenu.grid(row=4, column=0)

        def change_dropdown(*args):
            self._urui._ruleset = rulesets.builtin_ruleset_by_name(ruleset_var.get())

        ruleset_var.trace('w', change_dropdown)

        # New game button
        ng = Button(self,
                    text="New game",
                    height=2,
                    width=10,
                    command=self._urui._new_game)
        ng.grid(row=5, column=0, sticky=S)

    def on_closing(self):
        self._urui._opts_ui = None
        self._parent.destroy()

    def _update_options(self):
        self._urui._nrplayers = self._nrplayers.get()
        self._urui._initAI()

    def __window_resized(self, event):
        # Do nothing for now
        pass

    def show(self):
        print(self._nrplayers.get())


class RulesUI(Frame):
    def __init__(self, parent, urui, ruleset):
        self._parent = parent
        self._urui = urui
        Frame.__init__(self, parent)
        self.__initUI(ruleset)
        parent.protocol("WM_DELETE_WINDOW", self.on_closing)

    def __initUI(self, ruleset):
        self._parent.title("Rules")
        self.pack(fill=BOTH, expand=1)
        self.bind("<Configure>", self.__window_resized)

        rules = ruleset.rules_explanation()

        t = Text(self, height=30, width=40, font=('Arial', 14), wrap=WORD)
        s = Scrollbar(self)
        t.pack(side=LEFT, fill=Y)
        s.pack(side=RIGHT, fill=Y)
        t.insert(END, rules)
        s.config(command=t.yview)
        t.config(yscrollcommand=s.set)

    def on_closing(self):
        self._urui._showing_path = False
        self._urui.canvas.delete("path")
        self._urui._rules_ui = None
        self._parent.destroy()

    def _update_options(self):
        self._urui._nrplayers = self._nrplayers.get()
        self._urui._initAI()

    def __window_resized(self, event):
        # Do nothing for now
        pass

    def show(self):
        print(self._nrplayers.get())

def main():
   main_window = Tk()

   if len(sys.argv) > 1:
      ruleset = rulesets.from_filename(sys.argv[1])
   else:
      ruleset = rulesets.default_ruleset()

   UrUI(main_window, ruleset)
   main_window.mainloop()
