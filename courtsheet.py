"""CourtSheet - broadcast spotting sheet. A Matthew Rice Productions Product."""
import base64, io, json, os, sys, tkinter as tk
from PIL import Image, ImageTk
from tkinter import filedialog, simpledialog

NAVY, BLUE, RED, LIGHT, GRAY = "#0A192F", "#066BFB", "#F02D34", "#F0F1F3", "#838994"
BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "courtsheet.txt")
NAMES = os.path.splitext(CONFIG)[0] + "_names.json"
XS = [0, 52, 103, 256, 647] + [647 + 102 * i for i in range(1, 11)]
HEADS = ["PTS", "2PTA", "2PTM", "3PTA", "3PTM", "ASTS", "REB", "FTA", "FTM", "FOULS"]

def asset(name):
    return os.path.join(BASE, "assets", name)

def stat_values(s):
    g = lambda k: s.get(k, 0)
    # The file's fg totals include threes, so subtract them to get twos.
    return [g("pts"), g("fga") - g("tpa"), g("fgm") - g("tpm"), g("tpa"), g("tpm"),
            g("ast"), g("reb"), g("fta"), g("ftm"), g("pf")]

def players(team, on_court):
    found = [p for p in team.get("players", []) if bool(p.get("isOnCourt")) == on_court]
    return sorted(found, key=lambda p: int(p.get("number", 0)))

def ink(color):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "black" if r * .299 + g * .587 + b * .114 > 150 else "white"

def text(c, x, y, value, size, max_w, color="black", heavy=False, anchor="center"):
    size = max(int(size), 7)
    font = lambda n: ("Arial Black", -n) if heavy else ("Arial", -n, "bold")
    item = c.create_text(x, y, text=str(value), font=font(size), fill=color, anchor=anchor)
    while size > 7:
        x1, _, x2, _ = c.bbox(item)
        if x2 - x1 <= max_w:
            break
        size -= 1
        c.itemconfigure(item, font=font(size))

def draw_player(c, p, color, left, top, width, height):
    sx, sy = width / 1667, height / 187
    s = min(sx, sy)
    X = lambda v: left + v * sx
    Y = lambda v: top + v * sy

    def box(x1, y1, x2, y2, fill=LIGHT):
        c.create_rectangle(X(x1), Y(y1), X(x2), Y(y2), fill=fill, outline="black")

    def put(x1, y1, x2, y2, value, size, **kw):
        text(c, X((x1 + x2) / 2), Y((y1 + y2) / 2), value, size * s, (x2 - x1) * sx - 4, **kw)

    first, last = p.get("firstName", ""), p.get("name", "")
    for i, value in enumerate([p.get("classYear", "").upper(), p.get("height", "").replace("-", "'"),
                               first.upper(), p.get("position", "")]):
        box(XS[i], 0, XS[i + 1], 36, "#D9DADD")
        put(XS[i], 0, XS[i + 1], 36, value, 27)
    box(0, 36, 103, 187, color)
    put(0, 36, 103, 187, p.get("number", ""), 95, color=ink(color), heavy=True)
    box(103, 36, 647, 137)
    text(c, X(115), Y(86), last.upper(), 78 * s, 520 * sx, heavy=True, anchor="w")
    box(103, 137, 647, 187)
    put(103, 137, 647, 187, p.get("seasonStats", ""), 40, color=BLUE)
    for i, value in enumerate(stat_values(p.get("stats", {}))):
        x1, x2 = XS[i + 4], XS[i + 5]
        box(x1, 0, x2, 36, "#D9DADD")
        put(x1, 0, x2, 36, HEADS[i], 27)
        box(x1, 36, x2, 187)
        put(x1, 36, x2, 187, value, 78, color=RED if i == 9 and value >= 4 else NAVY)
    return X(XS[2]), Y(0), X(XS[3]), Y(36)  # first name box, for clicking

class App:
    def __init__(self, root):
        self.root, self.data, self.path, self.stamp = root, {}, None, None
        self.logos = {}
        self.on_bench, self.buttons, self.hits = {"home": False, "away": False}, {}, []
        try:
            with open(NAMES, encoding="utf-8") as f:
                self.names = json.load(f)
        except (OSError, ValueError):
            self.names = {}
        root.title("CourtSheet")
        root.geometry("1400x900")
        self.icon = tk.PhotoImage(file=asset("icon.png"))
        root.iconphoto(True, self.icon)
        self.logo = tk.PhotoImage(file=asset("logo.png"))
        self.mrp = tk.PhotoImage(file=asset("mrp.png"))

        bar = tk.Frame(root, bg="white")
        bar.pack(fill="x")
        tk.Label(bar, image=self.logo, bg="white").pack(side="left", padx=8, pady=4)
        button = dict(bg=BLUE, fg="white", relief="flat", font=("Arial", 11, "bold"), padx=12)
        tk.Button(bar, text="Open game file", command=self.choose, **button).pack(side="right", padx=6)
        for side in ("away", "home"):
            self.buttons[side] = tk.Button(bar, text=f"{side.title()} bench",
                                           command=lambda s=side: self.toggle(s), **button)
            self.buttons[side].pack(side="right", padx=6)
        self.status = tk.Label(bar, bg="white", fg=GRAY, font=("Arial", 11))
        self.status.pack(side="right", padx=12)

        foot = tk.Frame(root, bg=NAVY)
        foot.pack(side="bottom", fill="x")
        tk.Label(foot, image=self.mrp, bg=NAVY).pack(side="left", padx=10, pady=3)
        tk.Label(foot, text="A Matthew Rice Productions Product", bg=NAVY, fg="white",
                 font=("Arial", 10, "bold")).pack(side="left")

        self.canvas = tk.Canvas(root, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.canvas.bind("<Button-1>", self.click)

        saved = sys.argv[1] if len(sys.argv) > 1 else None
        if not saved and os.path.exists(CONFIG):
            with open(CONFIG, encoding="utf-8") as f:
                saved = f.read().strip()
        self.path = saved
        self.poll()

    def choose(self):
        path = filedialog.askopenfilename(filetypes=[("Game file", "*.json")])
        if path:
            self.path, self.stamp = path, None
            with open(CONFIG, "w", encoding="utf-8") as f:
                f.write(path)

    def poll(self):
        if not self.path:
            self.status.config(text="Open your live.json to start")
        else:
            try:
                stamp = os.stat(self.path).st_mtime_ns
                if stamp != self.stamp:
                    with open(self.path, encoding="utf-8-sig") as f:
                        self.data = json.load(f)
                    self.stamp = stamp
                    self.status.config(text=f"Quarter {self.data.get('quarter', '')}", fg=GRAY)
                    self.draw()
            except (OSError, ValueError):
                # Missing or half-written file: keep the last good sheet and retry.
                self.status.config(text="Can't read game file, retrying", fg=RED)
                self.stamp = None
        self.root.after(500, self.poll)

    def team_logo(self, data):
        if data not in self.logos:
            try:
                image = Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1])))
                image.thumbnail((64, 44))
                self.logos[data] = ImageTk.PhotoImage(image)
            except Exception:
                self.logos[data] = None  # A bad logo shouldn't stop the sheet.
        return self.logos[data]

    def banner(self, c, team, left, top, width, bench):
        color = team.get("color", NAVY)
        c.create_rectangle(left, top, left + width, top + 48, fill=color, outline="")
        t = team.get("timeouts", {})
        label = (f"{team.get('name', '')}      "
                 f"Timeouts: {t.get('full', 0)} full, {t.get('thirty', 0)} thirty")
        label = ("BENCH   " if bench else "") + label
        logo = self.team_logo(team["logo"]) if team.get("logo") else None
        x = left + 10
        if logo:
            c.create_image(left + 36, top + 24, image=logo)
            x = left + 76
        text(c, x, top + 24, label, 19, left + width - x - 10, color=ink(color), anchor="w")

    def draw(self):
        c, w, h = self.canvas, self.canvas.winfo_width(), self.canvas.winfo_height()
        c.delete("all")
        self.hits = []
        col = (w - 8) / 2
        for n, side in enumerate(("home", "away")):
            team = self.data.get(side)
            if not team:
                continue
            left, bench = n * (col + 8), self.on_bench[side]
            self.banner(c, team, left, 0, col, bench)
            shown = players(team, not bench)
            row = (h - 50) / max(5, len(shown))
            for i, p in enumerate(shown):
                key = f"{team.get('name', '')}|{p.get('number')}"
                full = str(p.get("name", "")).strip()
                head, _, tail = full.partition(" ")
                # "First Last" in one field: split it. A typed first name still wins.
                first = p.get("firstName") or self.names.get(key) or (head if tail else "")
                last = tail.strip() if tail and full.startswith(first + " ") else full
                box = draw_player(c, {**p, "firstName": first or "+ first", "name": last},
                                  team.get("color", NAVY), left, 50 + i * row, col - 1, row - 2)
                self.hits.append((box, key, first))

    def click(self, event):
        for (x1, y1, x2, y2), key, first in self.hits:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                name = simpledialog.askstring("First name", "First name:",
                                              initialvalue=first, parent=self.root)
                if name is not None:
                    self.names[key] = name.strip()
                    with open(NAMES, "w", encoding="utf-8") as f:
                        json.dump(self.names, f)
                    self.draw()
                return

    def toggle(self, side):
        self.on_bench[side] = not self.on_bench[side]
        view = "on court" if self.on_bench[side] else "bench"
        self.buttons[side].config(text=f"{side.title()} {view}")
        self.draw()

def splash(root):
    root.withdraw()
    win = tk.Toplevel(root, bg="white", highlightthickness=3, highlightbackground=NAVY)
    win.overrideredirect(True)
    x, y = (win.winfo_screenwidth() - 520) // 2, (win.winfo_screenheight() - 240) // 2
    win.geometry(f"520x240+{x}+{y}")
    win.logo = tk.PhotoImage(file=asset("logo.png"))
    tk.Label(win, image=win.logo, bg="white").pack(pady=(50, 25))
    track = tk.Canvas(win, width=360, height=8, bg=LIGHT, highlightthickness=0)
    track.pack()
    fill = track.create_rectangle(0, 0, 0, 8, fill=BLUE, outline="")
    tk.Label(win, text="A Matthew Rice Productions Product", bg="white", fg=GRAY,
             font=("Arial", 10, "bold")).pack(side="bottom", pady=14)

    def step(n=0):
        track.coords(fill, 0, 0, n * 9, 8)
        if n < 40:
            root.after(50, step, n + 1)
        else:
            win.destroy()
            root.deiconify()
            root.state("zoomed") if os.name == "nt" else None

    step()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    splash(root)
    root.mainloop()
