from src.ui.interface import *

if __name__ == "__main__":
    app = Interface()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
    
