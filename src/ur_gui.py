import sys
from Tkinter import Tk

from gamestate import *
from gui import *

if len(sys.argv) > 1:
    ruleset = sys.argv[1]
else:
    ruleset = None

game_state = GameState(ruleset)

main_window = Tk()
UrUI(main_window, game_state)
main_window.mainloop()
