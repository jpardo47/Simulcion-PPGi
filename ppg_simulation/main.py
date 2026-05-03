import tkinter as tk
from gui.app import PPGSimulatorApp


def main():
    root = tk.Tk()
    app  = PPGSimulatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
