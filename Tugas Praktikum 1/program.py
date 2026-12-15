"""
Largest Monotonically Increasing Subsequence (LMIS) dengan TREE + gambar tree

Aturan tree (sesuai slide hal. 3):
  - Root = vertex kosong, anak root = semua elemen deret.
  - Anak sebuah vertex = elemen setelahnya yang nilainya lebih besar.
  - Path root -> leaf terpanjang = LMIS (digambar berwarna merah).

Butuh matplotlib:  pip install matplotlib
"""

import re

DEMO = [4, 1, 13, 7, 0, 2, 8, 11, 3]
MAX_N = 12   # dibatasi agar gambar tetap terbaca


class Node:
    def __init__(self, value=None, index=-1):
        self.value = value
        self.index = index
        self.children = []
        self.height = 1          # jumlah vertex pada path terpanjang ke bawah


def build_tree(seq):
    root = Node()

    def expand(node):
        for j in range(node.index + 1, len(seq)):
            if node.index == -1 or seq[j] > node.value:
                child = Node(seq[j], j)
                node.children.append(child)
                expand(child)
        if node.children:
            node.height = 1 + max(c.height for c in node.children)

    expand(root)
    return root


def longest_paths(root):
    """Semua path terpanjang dari root ke leaf (tanpa root)."""
    hasil = []

    def walk(node, path):
        if not node.children:
            hasil.append(path)
            return
        for c in node.children:
            if c.height == node.height - 1:
                walk(c, path + [c.value])

    walk(root, [])
    return hasil


def count_nodes(node):
    return 1 + sum(count_nodes(c) for c in node.children)


#  Gambar
def layout(root):
    """Posisi (x, y) tiap node: daun berjajar, induk di tengah anak-anaknya."""
    pos, state = {}, {"x": 0}

    def place(node, depth):
        if not node.children:
            x = state["x"]
            state["x"] += 1
        else:
            xs = [place(c, depth + 1) for c in node.children]
            x = (xs[0] + xs[-1]) / 2
        pos[id(node)] = (x, -depth)
        return x

    place(root, 0)
    return pos


def draw_tree(root, solusi, seq):
    import matplotlib.pyplot as plt

    pos = layout(root)
    total = root.height - 1   # panjang LMIS
    n_leaf = max(x for x, _ in pos.values()) + 1
    kedalaman = -min(y for _, y in pos.values())

    fig, ax = plt.subplots(figsize=(max(9, n_leaf * 0.5), max(5, (kedalaman + 1) * 1.1)))
    ax.set_axis_off()

    # sisi
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        for c in node.children:
            terbaik = (c.height + d + 1 == root.height) and (node.height == c.height + 1)
            x1, y1 = pos[id(node)]
            x2, y2 = pos[id(c)]
            ax.plot([x1, x2], [y1, y2], color="red" if terbaik else "black",
                    lw=2.2 if terbaik else 1.1, zorder=1)
            stack.append((c, d + 1))

    # node
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        x, y = pos[id(node)]
        terbaik = node.height + d == root.height
        ax.scatter([x], [y], s=520, facecolor="#ffd9d9" if terbaik else "white",
                   edgecolor="red" if terbaik else "black", linewidth=1.5, zorder=2)
        if node is not root:
            ax.text(x, y, str(node.value), ha="center", va="center",
                    fontsize=9, fontweight="bold" if terbaik else "normal", zorder=3)
        stack.extend((c, d + 1) for c in node.children)

    hasil = "\n".join(" -> ".join(map(str, s)) for s in solusi)
    ax.set_title(f"Tree dari deret: {', '.join(map(str, seq))}\n"
                 f"LMIS (merah), panjang {total}:\n{hasil}", fontsize=11, pad=24)
    ax.margins(0.03)
    fig.tight_layout()
    return fig


#  Input & main
def baca_input():
    print("Masukkan deret bilangan (pisahkan dengan spasi atau koma).")
    print("Kosongkan lalu Enter untuk memakai contoh slide:", DEMO)
    try:
        teks = input("Deret: ").strip()
    except EOFError:      # mis. dijalankan di panel Output yang tidak bisa input
        teks = ""
    if not teks:
        return list(DEMO)
    token = [t for t in re.split(r"[,\s;]+", teks) if t]
    try:
        return [int(t) for t in token]
    except ValueError:
        try:
            return [float(t) for t in token]
        except ValueError:
            print("Input tidak valid, memakai contoh slide.")
            return list(DEMO)


def main():
    seq = baca_input()
    if len(seq) > MAX_N:
        print(f"Maksimal {MAX_N} bilangan agar gambar tree terbaca. "
              f"Hanya {MAX_N} bilangan pertama dipakai.")
        seq = seq[:MAX_N]

    root = build_tree(seq)
    solusi = longest_paths(root)

    print(f"\nDeret          : {seq}")
    print(f"Jumlah vertex  : {count_nodes(root)}")
    print(f"Panjang LMIS   : {root.height - 1}")
    print("Solusi         :")
    for s in solusi:
        print("   ", " -> ".join(map(str, s)))

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nmatplotlib belum terpasang. Jalankan: pip install matplotlib")
        return
    draw_tree(root, solusi, seq)
    plt.show()


if __name__ == "__main__":
    main()