import sys
from tkinter import Tk

from gui import UrUI
from ruleset import DEFAULT_RULESET

main_window = Tk()

if len(sys.argv) > 1:
    ruleset = sys.argv[1]
else:
    ruleset = DEFAULT_RULESET

UrUI(main_window, ruleset)
main_window.mainloop()
