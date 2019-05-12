import sys
from tkinter import Tk

from gamestate import *
from gui import *

if len(sys.argv) > 1:
    ruleset = sys.argv[1]
else:
    ruleset = None

main_window = Tk()
UrUI(main_window, ruleset)
main_window.mainloop()
