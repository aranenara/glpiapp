import tkinter as tk
from tkinter import ttk, messagebox

from src.glpi_client import GLPIError
from src.ui.colors import C


class Interface(tk.Tk):
    def __init__(self, computers, phones, peripherals, users):
        super().__init__()
        self.title("MGP")
        self.geometry("1200x750")
        self.minsize(800, 500)
        self.config(bg=C["bg"])

        self.repos = {
            "Ordinateurs": computers,
            "Téléphones": phones,
            "Casques audio": peripherals,
        }
        self.users_repo = users

        self.category_var = tk.StringVar(value="Ordinateurs")
        self.available_only_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="")

        self._items = []
        self._item_by_iid = {}
        self._users_full = []
        self._user_cache = {}

        self._build_ui()
        self._load_items()

    # ── Construction de l'UI ─────────────────────────────────────

    def _build_ui(self):
        # headers
        hdr = tk.Frame(self, background=C["header"], pady=14)
        hdr.pack(side="top", fill="x")
        left = tk.Frame(hdr, bg=C["header"])
        left.pack(side="left", padx=20)
        tk.Label(left, text="Métropole du Grand Paris", font=("Helvetica", 30, "bold"),
                 bg=C["header"], fg=C["white"]).pack(anchor="w")

        # barre d'outils
        toolbar = tk.Frame(self, bg=C["panel"], pady=8)
        toolbar.pack(side="top", fill="x")

        tk.Label(toolbar, text="Catégorie :", bg=C["panel"], fg=C["white"]).pack(side="left", padx=(20, 5))
        category_combo = ttk.Combobox(
            toolbar, textvariable=self.category_var,
            values=list(self.repos.keys()), state="readonly", width=20,
        )
        category_combo.pack(side="left")
        category_combo.bind("<<ComboboxSelected>>", lambda e: self._load_items())

        tk.Checkbutton(
            toolbar, text="Disponibles uniquement", variable=self.available_only_var,
            command=self._load_items, bg=C["panel"], fg=C["white"],
            selectcolor=C["card"], activebackground=C["panel"], activeforeground=C["white"],
        ).pack(side="left", padx=20)

        tk.Button(toolbar, text="Actualiser", command=self._load_items,
                  bg=C["accent"], fg=C["white"], relief="flat", padx=12).pack(side="left", padx=5)

        tk.Label(toolbar, textvariable=self.status_var, bg=C["panel"], fg=C["light"]).pack(side="right", padx=20)

        # liste du matériel
        tree_frame = tk.Frame(self, bg=C["bg"])
        tree_frame.pack(side="top", fill="both", expand=True, padx=20, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=C["card"], fieldbackground=C["card"],
                         foreground=C["blue"], rowheight=26, borderwidth=0)
        style.configure("Treeview.Heading", background=C["header"], foreground=C["blue"])
        style.map("Treeview", background=[("selected", C["accent"])],
                  foreground=[("selected", C["white"])])

        columns = ("user", "id", "name", "serial")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("user", text="Utilisateur")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Nom")
        self.tree.heading("serial", text="N° série")
        self.tree.column("user", width=280)
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("name", width=320)
        self.tree.column("serial", width=200)
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._update_action_buttons())

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # barre d'actions
        action_bar = tk.Frame(self, bg=C["bg"], pady=10)
        action_bar.pack(side="top", fill="x", padx=20)

        self.assign_btn = tk.Button(action_bar, text="Attribuer", command=self._on_assign,
                                     bg=C["green"], fg=C["white"], relief="flat", padx=12, state="disabled")
        self.assign_btn.pack(side="left", padx=5)

        self.change_btn = tk.Button(action_bar, text="Changer de matériel", command=self._on_change_material,
                                     bg=C["orange"], fg=C["white"], relief="flat", padx=12, state="disabled")
        self.change_btn.pack(side="left", padx=5)

        self.restitute_btn = tk.Button(action_bar, text="Restituer", command=self._on_restitute,
                                        bg=C["red"], fg=C["white"], relief="flat", padx=12, state="disabled")
        self.restitute_btn.pack(side="left", padx=5)

    # ── Chargement des données ───────────────────────────────────

    def _current_repo(self):
        return self.repos[self.category_var.get()]

    def _refresh_user_cache(self):
        try:
            self._users_full = self.users_repo.list_all()
        except GLPIError as e:
            messagebox.showerror("Erreur GLPI", str(e))
            self._users_full = []
        self._user_cache = {u["id"]: self.users_repo.display_name(u) for u in self._users_full}

    def _load_items(self):
        self._refresh_user_cache()
        repo = self._current_repo()
        try:
            items = repo.list_assignable()
        except GLPIError as e:
            messagebox.showerror("Erreur GLPI", str(e))
            items = []

        if self.available_only_var.get():
            items = [i for i in items if not i.get("users_id")]

        self._items = items
        self._item_by_iid = {}
        self.tree.delete(*self.tree.get_children())
        for item in items:
            users_id = item.get("users_id")
            user_label = self._user_cache.get(users_id, f"#{users_id}") if users_id else "Disponible"
            iid = str(item["id"])
            self.tree.insert("", "end", iid=iid,
                              values=(user_label, item["id"], item.get("name", ""), item.get("serial", "")))
            self._item_by_iid[iid] = item

        self.status_var.set(f"{len(items)} élément(s)")
        self._update_action_buttons()

    def _selected_item(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return self._item_by_iid.get(selection[0])

    def _update_action_buttons(self):
        item = self._selected_item()
        if item is None:
            self.assign_btn.config(state="disabled")
            self.change_btn.config(state="disabled")
            self.restitute_btn.config(state="disabled")
            return
        assigned = bool(item.get("users_id"))
        self.assign_btn.config(state="disabled" if assigned else "normal")
        self.change_btn.config(state="normal" if assigned else "disabled")
        self.restitute_btn.config(state="normal" if assigned else "disabled")

    # ── Actions ───────────────────────────────────────────────────

    def _on_assign(self):
        item = self._selected_item()
        if item is None:
            return
        choices = [(u["id"], self.users_repo.display_name(u)) for u in self._users_full]
        user_id = self._modal_select("Attribuer à un utilisateur", choices)
        if user_id is None:
            return
        try:
            self._current_repo().assign_to_user(item["id"], user_id)
        except GLPIError as e:
            messagebox.showerror("Erreur GLPI", str(e))
            return
        self._load_items()

    def _on_change_material(self):
        item = self._selected_item()
        if item is None:
            return
        user_id = item.get("users_id")
        repo = self._current_repo()
        try:
            candidates = [c for c in repo.list_assignable()
                          if not c.get("users_id") and c["id"] != item["id"]]
        except GLPIError as e:
            messagebox.showerror("Erreur GLPI", str(e))
            return
        if not candidates:
            messagebox.showinfo("Changement de matériel",
                                 "Aucun autre matériel disponible dans cette catégorie.")
            return
        choices = [(c["id"], f"#{c['id']} - {c.get('name', '')} ({c.get('serial', '')})") for c in candidates]
        new_item_id = self._modal_select("Choisir le nouveau matériel", choices)
        if new_item_id is None:
            return
        try:
            repo.replace(item["id"], new_item_id, user_id)
        except GLPIError as e:
            messagebox.showerror("Erreur GLPI", str(e))
            return
        self._load_items()

    def _on_restitute(self):
        item = self._selected_item()
        if item is None:
            return
        if not messagebox.askyesno("Restituer", f"Confirmer la restitution de « {item.get('name', '')} » ?"):
            return
        try:
            self._current_repo().unassign(item["id"])
        except GLPIError as e:
            messagebox.showerror("Erreur GLPI", str(e))
            return
        self._load_items()

    # ── Dialogue générique de sélection ──────────────────────────

    def _modal_select(self, title: str, choices: list[tuple[int, str]]):
        """Affiche une liste filtrable et renvoie la clé choisie, ou None si annulé."""
        result = {"value": None}

        top = tk.Toplevel(self)
        top.title(title)
        top.configure(bg=C["panel"])
        top.geometry("420x420")
        top.transient(self)
        top.grab_set()

        tk.Label(top, text=title, bg=C["panel"], fg=C["white"], font=("Helvetica", 12, "bold")).pack(
            anchor="w", padx=10, pady=(10, 0))

        search_var = tk.StringVar()
        entry = tk.Entry(top, textvariable=search_var, bg=C["card"], fg=C["blue"], insertbackground=C["blue"])
        entry.pack(fill="x", padx=10, pady=10)
        entry.focus_set()

        listbox = tk.Listbox(top, activestyle="dotbox", bg=C["card"], fg=C["white"],
                              selectbackground=C["accent"])
        listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        listbox._filtered = choices

        def populate(filter_text=""):
            listbox.delete(0, tk.END)
            filtered = [c for c in choices if filter_text.lower() in c[1].lower()]
            listbox._filtered = filtered
            for _, label in filtered:
                listbox.insert(tk.END, label)

        populate()
        entry.bind("<KeyRelease>", lambda e: populate(search_var.get()))

        def confirm(event=None):
            selection = listbox.curselection()
            if selection:
                result["value"] = listbox._filtered[selection[0]][0]
            top.destroy()

        def cancel():
            top.destroy()

        listbox.bind("<Double-Button-1>", confirm)

        btn_frame = tk.Frame(top, bg=C["panel"])
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(btn_frame, text="Valider", command=confirm,
                  bg=C["green"], fg=C["white"], relief="flat", padx=12).pack(side="right", padx=5)
        tk.Button(btn_frame, text="Annuler", command=cancel,
                  bg=C["gray"], fg=C["white"], relief="flat", padx=12).pack(side="right")

        top.wait_window()
        return result["value"]

    def on_close(self):
        self.destroy()
