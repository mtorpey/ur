import sys
from Tkinter import Tk

from gamestate import *
from gui import *

if len(sys.argv) > 1:
    ruleset = sys.argv[1]
else:
    ruleset = None

game_state = GameState(ruleset)

root = Tk()
UrUI(root, game_state)
root.mainloop()

