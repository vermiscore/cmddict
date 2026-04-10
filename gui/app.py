#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "../data/commands.json")

BG        = "#1a1f0f"
BG2       = "#252b14"
BG3       = "#2e3619"
BG4       = "#363f1e"
ACCENT    = "#8a9a5b"
ACCENT2   = "#c9a84c"
GREEN     = "#a8bc6e"
CREAM     = "#e8e0c8"
FG2       = "#9a9278"
AMBER     = "#d4a843"
RED       = "#c0674a"
BORDER    = "#3a4220"

def get_font(size=11, weight="normal"):
    for name in ("Courier Prime", "Source Code Pro", "Inconsolata",
                 "DejaVu Sans Mono", "Courier New"):
        return (name, size, weight)

F_SM   = get_font(9)
F_MD   = get_font(11)
F_BD   = get_font(11, "bold")
F_LG   = get_font(14, "bold")
F_XL   = get_font(18, "bold")
F_MONO = get_font(10)

def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def styled_entry(parent, font=None, width=None):
    kw = dict(bg=BG3, fg=CREAM, insertbackground=CREAM,
              relief="flat", highlightthickness=1,
              highlightbackground=BORDER, highlightcolor=ACCENT,
              font=font or F_MD)
    if width:
        kw["width"] = width
    return tk.Entry(parent, **kw)

# ── Add Window ───────────────────────────────────────────
class AddWindow(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.on_save = on_save
        self.title("New Command")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.geometry("520x600")
        self.grab_set()

        tk.Frame(self, bg=ACCENT, height=3).pack(fill="x")
        tk.Label(self, text="ADD NEW COMMAND", font=F_LG,
                 bg=BG, fg=ACCENT, pady=16).pack()
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=20)

        form = tk.Frame(self, bg=BG, padx=28, pady=16)
        form.pack(fill="both", expand=True)

        fields = [
            ("NAME",        "tar"),
            ("DESCRIPTION", "Archive and compress files"),
            ("CATEGORY",    "file / network / search / process / permission"),
            ("TAGS",        "archive, compress  (comma separated)"),
            ("EXAMPLE 1",   "tar -czf output.tar.gz directory/"),
            ("EXAMPLE 2",   "optional"),
        ]

        self.entries = {}
        for label, placeholder in fields:
            tk.Label(form, text=label, font=F_SM,
                     bg=BG, fg=ACCENT, anchor="w").pack(fill="x", pady=(8,2))
            e = styled_entry(form)
            e.pack(fill="x", ipady=5)
            e.insert(0, placeholder)
            e.config(fg=FG2)
            e.bind("<FocusIn>",  lambda ev, en=e, ph=placeholder: self._clear(ev, en, ph))
            e.bind("<FocusOut>", lambda ev, en=e, ph=placeholder: self._restore(ev, en, ph))
            self.entries[label] = e

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=20)
        btn_row = tk.Frame(self, bg=BG, pady=14)
        btn_row.pack()
        tk.Button(btn_row, text="SAVE", font=F_BD,
                  bg=ACCENT, fg=BG, relief="flat", padx=24, pady=7,
                  cursor="hand2", command=self._save).pack(side="left", padx=8)
        tk.Button(btn_row, text="CANCEL", font=F_BD,
                  bg=BG4, fg=FG2, relief="flat", padx=24, pady=7,
                  cursor="hand2", command=self.destroy).pack(side="left", padx=8)

    def _clear(self, event, entry, placeholder):
        if entry.get() == placeholder:
            entry.delete(0, "end")
            entry.config(fg=CREAM)

    def _restore(self, event, entry, placeholder):
        if entry.get() == "":
            entry.insert(0, placeholder)
            entry.config(fg=FG2)

    def _save(self):
        placeholders = {
            "NAME": "tar", "DESCRIPTION": "Archive and compress files",
            "CATEGORY": "file / network / search / process / permission",
            "TAGS": "archive, compress  (comma separated)",
            "EXAMPLE 1": "tar -czf output.tar.gz directory/", "EXAMPLE 2": "optional",
        }
        def val(k):
            v = self.entries[k].get().strip()
            return "" if v == placeholders.get(k, "") else v

        name = val("NAME")
        desc = val("DESCRIPTION")
        cat  = val("CATEGORY")
        tags = [t.strip() for t in val("TAGS").split(",") if t.strip()]
        ex1  = val("EXAMPLE 1")
        ex2  = val("EXAMPLE 2")

        if not name or not desc:
            messagebox.showerror("Error", "Name and Description are required.", parent=self)
            return

        examples = [ex1] if ex1 else []
        if ex2:
            examples.append(ex2)

        data = load_data()
        next_id = max((c["id"] for c in data), default=0) + 1
        data.insert(0, {
            "id": next_id, "name": name, "description": desc,
            "category": cat or "other", "tags": tags,
            "examples": examples, "favorite": False
        })
        save_data(data)
        self.on_save()
        self.destroy()

# ── Edit Window ──────────────────────────────────────────
class EditWindow(tk.Toplevel):
    def __init__(self, parent, cmd, on_save):
        super().__init__(parent)
        self.cmd = cmd
        self.on_save = on_save
        self.title("Edit Command")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.geometry("520x600")
        self.grab_set()

        tk.Frame(self, bg=ACCENT, height=3).pack(fill="x")
        tk.Label(self, text="EDIT COMMAND", font=F_LG,
                 bg=BG, fg=ACCENT, pady=16).pack()
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=20)

        form = tk.Frame(self, bg=BG, padx=28, pady=16)
        form.pack(fill="both", expand=True)

        fields = [
            ("NAME",        cmd["name"]),
            ("DESCRIPTION", cmd["description"]),
            ("CATEGORY",    cmd["category"]),
            ("TAGS",        ", ".join(cmd.get("tags", []))),
            ("EXAMPLE 1",   cmd["examples"][0] if len(cmd.get("examples", [])) > 0 else ""),
            ("EXAMPLE 2",   cmd["examples"][1] if len(cmd.get("examples", [])) > 1 else ""),
        ]

        self.entries = {}
        for label, value in fields:
            tk.Label(form, text=label, font=F_SM,
                     bg=BG, fg=ACCENT, anchor="w").pack(fill="x", pady=(8,2))
            e = styled_entry(form)
            e.pack(fill="x", ipady=5)
            e.insert(0, value)
            e.config(fg=CREAM)
            self.entries[label] = e

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=20)
        btn_row = tk.Frame(self, bg=BG, pady=14)
        btn_row.pack()
        tk.Button(btn_row, text="SAVE", font=F_BD,
                  bg=ACCENT, fg=BG, relief="flat", padx=24, pady=7,
                  cursor="hand2", command=self._save).pack(side="left", padx=8)
        tk.Button(btn_row, text="CANCEL", font=F_BD,
                  bg=BG4, fg=FG2, relief="flat", padx=24, pady=7,
                  cursor="hand2", command=self.destroy).pack(side="left", padx=8)

    def _save(self):
        name     = self.entries["NAME"].get().strip()
        desc     = self.entries["DESCRIPTION"].get().strip()
        cat      = self.entries["CATEGORY"].get().strip()
        tags     = [t.strip() for t in self.entries["TAGS"].get().split(",") if t.strip()]
        ex1      = self.entries["EXAMPLE 1"].get().strip()
        ex2      = self.entries["EXAMPLE 2"].get().strip()
        examples = [ex1] if ex1 else []
        if ex2:
            examples.append(ex2)

        if not name or not desc:
            messagebox.showerror("Error", "Name and Description are required.", parent=self)
            return

        data = load_data()
        for cmd in data:
            if cmd["id"] == self.cmd["id"]:
                cmd["name"]        = name
                cmd["description"] = desc
                cmd["category"]    = cat
                cmd["tags"]        = tags
                cmd["examples"]    = examples
                break
        save_data(data)
        self.on_save()
        self.destroy()

# ── Main App ─────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("cmddict  //  Linux Command Dictionary")
        self.geometry("940x620")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.data = load_data()
        self.selected = None
        self._build_ui()
        self._populate(self.data)

    def _build_ui(self):
        tk.Frame(self, bg=ACCENT, height=3).pack(fill="x")

        header = tk.Frame(self, bg=BG2, padx=24, pady=14)
        header.pack(fill="x")
        left_head = tk.Frame(header, bg=BG2)
        left_head.pack(side="left")
        tk.Label(left_head, text="cmddict", font=F_XL,
                 bg=BG2, fg=ACCENT).pack(side="left")
        tk.Label(left_head, text="  //  Linux Command Dictionary",
                 font=F_MD, bg=BG2, fg=FG2).pack(side="left", pady=(4,0))
        tk.Button(header, text="+ ADD COMMAND", font=F_BD,
                  bg=ACCENT2, fg=BG, relief="flat", padx=16, pady=6,
                  cursor="hand2", command=self._open_add).pack(side="right")

        search_outer = tk.Frame(self, bg=BG3, pady=1)
        search_outer.pack(fill="x")
        tk.Frame(self, bg=BG, height=8).pack(fill="x")
        search_bar = tk.Frame(search_outer, bg=BG3, padx=24, pady=5)
        search_bar.pack(fill="x")

        tk.Label(search_bar, text="⌕", font=get_font(14),
                 bg=BG3, fg=ACCENT).pack(side="left", padx=(0,8))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search)
        e = tk.Entry(search_bar, textvariable=self.search_var,
                     font=F_MD, bg=BG3, fg=CREAM,
                     insertbackground=CREAM, relief="flat",
                     highlightthickness=0)
        e.pack(side="left", fill="x", expand=True, ipady=2)
        e.insert(0, "Search commands, tags, descriptions...")
        e.config(fg=FG2)
        e.bind("<FocusIn>",  self._search_clear)
        e.bind("<FocusOut>", self._search_restore)
        self.search_entry = e

        # Category filter
        tk.Label(search_bar, text="Category:", font=F_SM,
                 bg=BG3, fg=FG2).pack(side="right", padx=(8,0))
        categories = ["all"] + sorted(set(c["category"] for c in self.data))
        self.cat_var = tk.StringVar(value="all")
        cat_menu = ttk.Combobox(search_bar, textvariable=self.cat_var,
                                values=categories, font=F_SM,
                                width=12, state="readonly")
        cat_menu.pack(side="right", padx=(8,0))
        cat_menu.bind("<<ComboboxSelected>>", self._on_search)

        # Favorite filter
        self.fav_filter_var = tk.BooleanVar(value=False)
        tk.Checkbutton(search_bar, text="★ Favorites only",
                       variable=self.fav_filter_var,
                       font=F_SM, bg=BG3, fg=AMBER,
                       selectcolor=BG4, activebackground=BG3,
                       activeforeground=AMBER,
                       command=self._on_search).pack(side="right", padx=(8,0))

        self.count_label = tk.Label(search_bar, text="", font=F_SM,
                                    bg=BG3, fg=FG2)
        self.count_label.pack(side="right", padx=(0,8))

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG, sashwidth=1, sashrelief="flat", sashpad=0)
        pane.pack(fill="both", expand=True)

        left = tk.Frame(pane, bg=BG)
        pane.add(left, minsize=320)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dict.Treeview",
                        background=BG2, foreground=CREAM,
                        fieldbackground=BG2, rowheight=26,
                        font=F_MD, borderwidth=0)
        style.configure("Dict.Treeview.Heading",
                        background=BG3, foreground=ACCENT,
                        font=F_BD, relief="flat", borderwidth=0,
                        padding=(4,2,4,2))
        style.map("Dict.Treeview",
                  background=[("selected", BG4)],
                  foreground=[("selected", ACCENT2)])

        self.tree = ttk.Treeview(left, style="Dict.Treeview",
                                 columns=("name", "category", "fav"),
                                 show="headings", selectmode="browse")
        self.tree.heading("name",     text="Command")
        self.tree.heading("category", text="Category")
        self.tree.heading("fav",      text="★")
        self.tree.column("name",     width=160, anchor="w")
        self.tree.column("category", width=120, anchor="w")
        self.tree.column("fav",      width=30,  anchor="center")

        sb = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        tk.Frame(pane, bg=BORDER, width=1).pack(fill="y")

        right = tk.Frame(pane, bg=BG2)
        pane.add(right, minsize=360)

        tk.Frame(right, bg=BG3, height=3).pack(fill="x")

        detail = tk.Frame(right, bg=BG2, padx=28, pady=24)
        detail.pack(fill="both", expand=True)

        name_row = tk.Frame(detail, bg=BG2)
        name_row.pack(fill="x", pady=(0,4))
        self.detail_name = tk.Label(name_row, text="Select a command",
                                    font=F_XL, bg=BG2, fg=GREEN)
        self.detail_name.pack(side="left")
        self.detail_cat = tk.Label(name_row, text="", font=F_SM, bg=BG2, fg=BG2)
        self.detail_cat.pack(side="left", padx=(10,0), pady=(6,0))

        tk.Frame(detail, bg=BORDER, height=1).pack(fill="x", pady=(8,12))
        self.detail_desc = tk.Label(detail, text="", font=F_MD,
                                    bg=BG2, fg=CREAM, wraplength=360, justify="left")
        self.detail_desc.pack(anchor="w")

        tk.Label(detail, text="TAGS", font=F_SM,
                 bg=BG2, fg=ACCENT).pack(anchor="w", pady=(16,4))
        self.detail_tags = tk.Label(detail, text="", font=F_SM,
                                    bg=BG2, fg=ACCENT2, wraplength=360, justify="left")
        self.detail_tags.pack(anchor="w")

        tk.Label(detail, text="EXAMPLES", font=F_SM,
                 bg=BG2, fg=ACCENT).pack(anchor="w", pady=(16,4))
        ex_frame = tk.Frame(detail, bg=BG3, highlightthickness=1,
                            highlightbackground=BORDER)
        ex_frame.pack(fill="x")
        self.detail_examples = tk.Text(ex_frame, font=F_MONO,
                                       bg=BG3, fg=GREEN, relief="flat",
                                       height=4, state="disabled",
                                       cursor="arrow", padx=12, pady=8,
                                       insertbackground=CREAM)
        self.detail_examples.pack(fill="x")

        tk.Frame(detail, bg=BORDER, height=1).pack(fill="x", pady=(20,16))

        btn_row = tk.Frame(detail, bg=BG2)
        btn_row.pack(anchor="w")

        self.fav_btn = tk.Button(btn_row, text="☆  ADD TO FAVORITES",
                                 font=F_BD, bg=BG3, fg=AMBER,
                                 relief="flat", padx=12, pady=7,
                                 cursor="hand2", activebackground=BG4,
                                 activeforeground=AMBER,
                                 command=self._toggle_fav)
        self.fav_btn.pack(side="left", padx=(0,8))

        tk.Button(btn_row, text="✎  EDIT", font=F_BD,
                  bg=BG3, fg=ACCENT, relief="flat", padx=12, pady=7,
                  cursor="hand2", activebackground=BG4,
                  command=self._edit_command).pack(side="left", padx=(0,8))

        tk.Button(btn_row, text="✕  DELETE", font=F_BD,
                  bg=BG3, fg=RED, relief="flat", padx=12, pady=7,
                  cursor="hand2", activebackground=BG4,
                  command=self._delete_command).pack(side="left")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")
        status = tk.Frame(self, bg=BG3, pady=5)
        status.pack(fill="x")
        self.status_label = tk.Label(status, text="Ready",
                                     font=F_SM, bg=BG3, fg=FG2)
        self.status_label.pack(side="left", padx=16)
        tk.Label(status, text="cmddict v1.0", font=F_SM,
                 bg=BG3, fg=BG4).pack(side="right", padx=16)

    def _populate(self, data):
        self.tree.delete(*self.tree.get_children())
        for cmd in data:
            star = "★" if cmd.get("favorite") else ""
            self.tree.insert("", "end", iid=str(cmd["id"]),
                             values=(cmd["name"], cmd["category"], star))
        self.count_label.config(text=f"{len(data)} commands")
        self.status_label.config(text=f"{len(data)} commands loaded")

    def _search_clear(self, event):
        if self.search_entry.get() == "Search commands, tags, descriptions...":
            self.search_entry.delete(0, "end")
            self.search_entry.config(fg=CREAM)

    def _search_restore(self, event):
        if self.search_entry.get() == "":
            self.search_entry.insert(0, "Search commands, tags, descriptions...")
            self.search_entry.config(fg=FG2)

    def _on_search(self, *args):
        if not hasattr(self, "tree"):
            return
        kw = self.search_var.get().lower()
        placeholder = "search commands, tags, descriptions..."
        if kw == placeholder:
            kw = ""
        cat      = self.cat_var.get() if hasattr(self, "cat_var") else "all"
        fav_only = self.fav_filter_var.get() if hasattr(self, "fav_filter_var") else False
        filtered = [c for c in self.data if
                    (cat == "all" or c["category"] == cat) and
                    (not fav_only or c.get("favorite", False)) and
                    (not kw or
                     kw in c["name"].lower() or
                     kw in c["description"].lower() or
                     any(kw in t.lower() for t in c["tags"]))]
        self._populate(filtered)
        self.status_label.config(text=f"{len(filtered)} results")

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        cmd_id = int(sel[0])
        self.selected = next((c for c in self.data if c["id"] == cmd_id), None)
        if self.selected:
            self._show_detail(self.selected)
            self.status_label.config(text=f"Viewing: {self.selected['name']}")

    def _show_detail(self, cmd):
        self.detail_name.config(text=cmd["name"])
        self.detail_cat.config(text=f" {cmd['category'].upper()} ",
                               bg=BG4, fg=ACCENT2, padx=6, pady=2, relief="flat")
        self.detail_desc.config(text=cmd["description"])
        tags_text = "  ".join(f"#{t}" for t in cmd["tags"]) if cmd["tags"] else "—"
        self.detail_tags.config(text=tags_text)
        self.detail_examples.config(state="normal")
        self.detail_examples.delete("1.0", "end")
        for ex in cmd["examples"]:
            self.detail_examples.insert("end", f"$ {ex}\n")
        self.detail_examples.config(state="disabled")
        if cmd.get("favorite"):
            self.fav_btn.config(text="★  REMOVE FROM FAVORITES", fg=AMBER)
        else:
            self.fav_btn.config(text="☆  ADD TO FAVORITES", fg=FG2)

    def _toggle_fav(self):
        if not self.selected:
            return
        for cmd in self.data:
            if cmd["id"] == self.selected["id"]:
                cmd["favorite"] = not cmd.get("favorite", False)
                self.selected = cmd
                break
        save_data(self.data)
        self._populate(self.data)
        self._show_detail(self.selected)

    def _edit_command(self):
        if not self.selected:
            return
        def on_save():
            self.data = load_data()
            self._populate(self.data)
            updated = next((c for c in self.data if c["id"] == self.selected["id"]), None)
            if updated:
                self.selected = updated
                self._show_detail(updated)
        EditWindow(self, self.selected, on_save)

    def _delete_command(self):
        if not self.selected:
            return
        name = self.selected["name"]
        if messagebox.askyesno("Delete", f"Delete '{name}'?"):
            self.data = [c for c in self.data if c["id"] != self.selected["id"]]
            save_data(self.data)
            self._populate(self.data)
            self.selected = None
            self.detail_name.config(text="Select a command")
            self.detail_cat.config(text="", bg=BG2)
            self.detail_desc.config(text="")
            self.detail_tags.config(text="")
            self.detail_examples.config(state="normal")
            self.detail_examples.delete("1.0", "end")
            self.detail_examples.config(state="disabled")
            self.fav_btn.config(text="☆  ADD TO FAVORITES", fg=FG2)
            self.status_label.config(text=f"'{name}' deleted.")

    def _open_add(self):
        def on_save():
            self.data = load_data()
            categories = ["all"] + sorted(set(c["category"] for c in self.data))
            self._populate(self.data)
        AddWindow(self, on_save)

if __name__ == "__main__":
    app = App()
    app.mainloop()
