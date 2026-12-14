"""Knight's Tour: open & closed tour (Warnsdorff + backtracking) dengan GUI Tkinter."""
import random
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

MOVES = ((2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1))
BOARD_PX = 560


# ===================== ALGORITMA =====================
def neighbors(n):
    """Graf papan: tiap kotak -> daftar kotak yang bisa dicapai kuda."""
    return {(r, c): [(r + dr, c + dc) for dr, dc in MOVES
                     if 0 <= r + dr < n and 0 <= c + dc < n]
            for r in range(n) for c in range(n)}


def impossible_reason(n, start, closed):
    """Kasus yang secara matematis pasti tidak punya solusi."""
    if n < 5:
        return "Papan lebih kecil dari 5x5 tidak didukung (tidak ada tour)."
    if closed and (n % 2 or n < 6):
        return "Closed tour hanya ada jika ukuran papan genap dan minimal 6."
    if not closed and n % 2 and sum(start) % 2:
        return ("Pada papan ganjil, open tour harus mulai dari kotak yang\n"
                "warnanya sama dengan pojok kiri atas.")
    return None


def search(n, start, closed, node_limit):
    """Satu percobaan DFS. Mengembalikan path, atau None jika melewati batas."""
    graph = neighbors(n)
    path, visited = [start], {start}
    nodes = 0
    center = (n - 1) / 2

    def degree(sq):
        return sum(x not in visited for x in graph[sq])

    def priority(sq):
        # Warnsdorff: derajat terkecil; seri -> terjauh dari pusat -> acak
        dist = (sq[0] - center) ** 2 + (sq[1] - center) ** 2
        return degree(sq), -dist, random.random()

    def dfs(current):
        nonlocal nodes
        if len(path) == n * n:
            return not closed or start in graph[current]
        nodes += 1
        if nodes > node_limit:
            return False
        # Pruning closed tour: kotak awal harus masih bisa didatangi
        if closed and all(x in visited for x in graph[start]):
            return False
        for nxt in sorted((x for x in graph[current] if x not in visited), key=priority):
            path.append(nxt)
            visited.add(nxt)
            if dfs(nxt):
                return True
            path.pop()
            visited.remove(nxt)
        return False

    return path if dfs(start) else None


def solve(n, start, closed, time_limit=15):
    """Ulangi pencarian (random restart) sampai ketemu atau waktu habis."""
    # Closed tour adalah siklus: cukup cari dari pojok, lalu diputar ke start
    origin = (0, 0) if closed else start
    deadline = time.time() + time_limit
    while time.time() < deadline:
        path = search(n, origin, closed, node_limit=n * n * 20)
        if path:
            if closed:
                i = path.index(start)
                path = path[i:] + path[:i]
            return path
    return None


def is_valid(n, path, closed):
    """Verifikasi mandiri: semua kotak sekali dan tiap langkah berbentuk L."""
    def is_l(a, b):
        return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]
    return (len(path) == n * n == len(set(path))
            and all(is_l(a, b) for a, b in zip(path, path[1:]))
            and (not closed or is_l(path[-1], path[0])))


def notation(sq, n):
    return f"{chr(ord('a') + sq[1])}{n - sq[0]}"


# ===================== TAMPILAN =====================
class App:
    def __init__(self, root):
        self.root = root
        root.title("The Knight's Tour")
        self.size = tk.IntVar(value=8)
        self.mode = tk.StringVar(value="open")
        self.speed = tk.IntVar(value=150)
        self.numbers = tk.BooleanVar(value=True)
        self.lines = tk.BooleanVar(value=True)
        self.n, self.start = 8, (0, 0)
        self.path, self.step, self.job = [], 0, None

        self.canvas = tk.Canvas(root, width=BOARD_PX, height=BOARD_PX, highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.click)

        panel = ttk.Frame(root, padding=10)
        panel.grid(row=0, column=1, sticky="ns")

        def add(widget):
            widget.pack(fill="x", pady=3)
            return widget

        add(ttk.Label(panel, text="Ukuran papan (5-12)"))
        add(ttk.Spinbox(panel, from_=5, to=12, textvariable=self.size,
                        state="readonly", command=self.reset))
        add(ttk.Radiobutton(panel, text="Open tour", value="open",
                            variable=self.mode, command=self.reset))
        add(ttk.Radiobutton(panel, text="Closed tour", value="closed",
                            variable=self.mode, command=self.reset))
        add(ttk.Button(panel, text="Cari / cari rute lain", command=self.run))
        add(ttk.Button(panel, text="Kotak awal acak", command=self.random_start))
        add(ttk.Separator(panel))
        add(ttk.Button(panel, text="Putar / Jeda", command=self.toggle))
        add(ttk.Button(panel, text="◀ Mundur", command=lambda: self.move(-1)))
        add(ttk.Button(panel, text="Maju ▶", command=lambda: self.move(1)))
        add(ttk.Button(panel, text="Tampilkan semua", command=lambda: self.move(10**6)))
        add(ttk.Label(panel, text="Jeda animasi (ms)"))
        add(ttk.Scale(panel, from_=20, to=800, variable=self.speed))
        add(ttk.Checkbutton(panel, text="Nomor langkah", variable=self.numbers, command=self.draw))
        add(ttk.Checkbutton(panel, text="Garis rute", variable=self.lines, command=self.draw))
        add(ttk.Button(panel, text="Simpan rute (.txt)", command=self.save))

        self.status = ttk.Label(root, padding=6)
        self.status.grid(row=1, column=0, columnspan=2, sticky="w")
        self.reset()

    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None

    def reset(self):
        self.stop()
        self.n = self.size.get()
        if max(self.start) >= self.n:
            self.start = (0, 0)
        self.path, self.step = [], 0
        self.status.config(text=f"Klik kotak awal (sekarang {notation(self.start, self.n)}), lalu tekan Cari.")
        self.draw()

    def click(self, event):
        cell = BOARD_PX / self.n
        sq = (int(event.y // cell), int(event.x // cell))
        if max(sq) < self.n:
            self.start = sq
            self.reset()

    def random_start(self):
        closed = self.mode.get() == "closed"
        n = self.size.get()
        self.start = random.choice([(r, c) for r in range(n) for c in range(n)
                                    if closed or n % 2 == 0 or (r + c) % 2 == 0])
        self.reset()

    def run(self):
        self.reset()
        closed = self.mode.get() == "closed"
        reason = impossible_reason(self.n, self.start, closed)
        if reason:
            messagebox.showwarning("Tidak ada solusi", reason)
            return
        self.status.config(text="Mencari rute...")
        self.root.update()
        began = time.time()
        path = solve(self.n, self.start, closed)
        if not path or not is_valid(self.n, path, closed):
            self.status.config(text="Belum ketemu dalam batas waktu. Coba tekan Cari lagi.")
            return
        self.path = path
        self.info = (f"{'Closed' if closed else 'Open'} tour ditemukan dalam "
                     f"{time.time() - began:.3f} detik")
        self.toggle()

    def toggle(self):
        if self.job:
            self.stop()
        elif self.path:
            if self.step >= len(self.path) - 1:
                self.step = 0
            self.animate()

    def animate(self):
        self.draw()
        if self.step < len(self.path) - 1:
            def next_step():
                self.step += 1
                self.animate()
            self.job = self.root.after(self.speed.get(), next_step)
        else:
            self.job = None

    def move(self, delta):
        self.stop()
        if self.path:
            self.step = max(0, min(len(self.path) - 1, self.step + delta))
            self.draw()

    def draw(self):
        cv, n = self.canvas, self.n
        cell = BOARD_PX / n
        cv.delete("all")

        def mid(sq):
            return (sq[1] + .5) * cell, (sq[0] + .5) * cell

        for r in range(n):
            for c in range(n):
                cv.create_rectangle(c * cell, r * cell, (c + 1) * cell, (r + 1) * cell,
                                    fill="#d18b47" if (r + c) % 2 else "#ffce9e", width=0)
        shown = self.path[:self.step + 1]
        done = bool(self.path) and len(shown) == n * n
        if self.lines.get() and len(shown) > 1:
            points = [mid(s) for s in shown]
            if done and self.mode.get() == "closed":
                points.append(points[0])
            cv.create_line(*[v for p in points for v in p], width=2, fill="#222",
                           arrow="last")
        if self.numbers.get():
            for i, sq in enumerate(shown, 1):
                x, y = mid(sq)
                cv.create_text(x - cell * .28, y - cell * .3, text=i, fill="#103a8c",
                               font=("Arial", max(8, int(cell / 7)), "bold"))
        x, y = mid(self.start)
        cv.create_oval(x - 6, y - 6, x + 6, y + 6, fill="green", outline="")
        x, y = mid(shown[-1] if shown else self.start)
        cv.create_text(x, y, text="♞", font=("Arial", int(cell / 2)))
        if self.path:
            self.status.config(text=f"{self.info} | langkah {len(shown)}/{n * n} "
                                    f"| posisi {notation(shown[-1], n)}")

    def save(self):
        if not self.path:
            messagebox.showinfo("Simpan", "Cari rute dulu.")
            return
        name = filedialog.asksaveasfilename(defaultextension=".txt")
        if name:
            with open(name, "w", encoding="utf-8") as f:
                f.write(f"{self.info}\nPapan {self.n}x{self.n}\n")
                for i, sq in enumerate(self.path, 1):
                    f.write(f"{i}. {notation(sq, self.n)}\n")


if __name__ == "__main__":
    window = tk.Tk()
    window.resizable(False, False)
    App(window)
    window.mainloop()