"""Optional local 3D visualization. The simulation itself is dependency-free."""
import math

COLORS = {"A": "#22c55e", "T": "#ef4444", "C": "#38bdf8", "G": "#fbbf24"}


def show(universe):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig = plt.figure(figsize=(12, 6), layout="constrained")
    space = fig.add_subplot(121, projection="3d")
    dna = fig.add_subplot(122, projection="3d")
    c = universe.config
    active = [i for i, s in enumerate(universe.sites) if s.active]
    empty = [i for i, s in enumerate(universe.sites) if not s.active]
    for indices, color, size, alpha in ((empty, "#94a3b8", 7, .12),
                                        (active, "#14b8a6", 50, .95)):
        if indices:
            points = list(zip(*(universe.coords(i) for i in indices)))
            space.scatter(*points, c=color, s=size, alpha=alpha)
    space.set(xlim=(-.5, c.width-.5), ylim=(-.5, c.height-.5),
              zlim=(-.5, c.depth-.5), xlabel="X", ylabel="Y", zlabel="Z",
              title=f"Universe | tick {universe.tick} | {len(active)} active")
    space.set_box_aspect((c.width, c.height, c.depth))
    i = universe.origin if universe.origin in active else active[0] if active else None
    if i is not None:
        site = universe.sites[i]
        strand, partner = site.genome.strand, site.genome.complement
        a, b = [], []
        for j, (left, right) in enumerate(zip(strand, partner)):
            angle = j * 2 * math.pi / 10.5
            p = (math.cos(angle), math.sin(angle), j * .34)
            q = (-p[0], -p[1], p[2])
            a.append(p)
            b.append(q)
            mid = (0, 0, p[2])
            for point, base in ((p, left), (q, right)):
                dna.plot(*zip(point, mid), color=COLORS[base], linewidth=1.8)
        dna.plot(*zip(*a), color="#475569", linewidth=1.3)
        dna.plot(*zip(*b), color="#475569", linewidth=1.3)
        dna.set_box_aspect((2, 2, max(2, len(strand)*.34)))
        dna.set(title=f"Genome at {universe.coords(i)} | {len(strand)} base pairs",
                xlabel="Helix X", ylabel="Helix Y", zlabel="Sequence")
        dna.legend(handles=[Line2D([0], [0], color=color, label=base)
                            for base, color in COLORS.items()], loc="upper right")
    else:
        dna.set_title("No active genome to display")
        dna.set_axis_off()
    fig.suptitle("OneLife v2 — digital DNA, not molecular chemistry")
    plt.show()
