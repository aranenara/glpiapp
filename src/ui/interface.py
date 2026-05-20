import tkinter as tk
from src.ui.colors import *

class Interface(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MGP")
        self.geometry("1200x750")
        self.minsize(800, 500)
        self.config(bg=C["bg"])
        self.inventory_data = {"Dotation": [], "Changement": [], "Restitution": []}
    

    def _build_ui(self):
        # headers
        hdr = tk.Frame(self,background=C["header"],pady=14)
        hdr.pack(side="top", fill="x")
        left = tk.Frame(hdr, bg=C["header"])
        left.pack(side="left", padx=20)
        tk.Label(left, text="Entreprise", font=("Helvetica", 30, "bold"),
                 bg=C["header"], fg=C["white"]).pack(anchor="w")
    
    def on_close(self):         
        self.destroy()
