"""Optional native v5 3D viewer; sunlight and physical links."""
import time


class Viewer:
    def __init__(self, u):
        import matplotlib.pyplot as plt
        self.plt = plt
        plt.ion()
        self.fig = plt.figure(figsize=(10,7))
        self.ax = self.fig.add_subplot(111,projection="3d")
        self.last = 0
        self.update(u,True)

    def update(self,u,force=False):
        if not self.plt.fignum_exists(self.fig.number):
            return
        now = time.perf_counter()
        if not force and now-self.last < .25:
            return
        self.last = now
        ax,c = self.ax,u.config
        elevation,azimuth = ax.elev,ax.azim
        ax.clear()
        ax.view_init(elevation,azimuth)
        cells = list(u.cells.values())
        if cells:
            positions = list(zip(*(u.coords(cell.pos) for cell in cells)))
            colors = ["#eab308" if u._sunlit(cell.pos) else "#64748b" for cell in cells]
            ax.scatter(*positions,c=colors,s=32)
            for cell in cells:
                for cid in cell.bonds:
                    if cid>cell.id:
                        other=u.cells[cid]
                        ax.plot(*zip(u.coords(cell.pos),u.coords(other.pos)),color="#8b5cf6",linewidth=1.4)
        ax.scatter([(c.width-1)/2],[(c.height-1)/2],[c.depth+.6],c=["#eab308" if u.energy_input else "#64748b"],s=180,marker="o",label="Sun +Z")
        ax.set(xlim=(-.5,c.width-.5),ylim=(-.5,c.height-.5),zlim=(-.5,c.depth+1.2),
               xlabel="X",ylabel="Y",zlabel="Z",
               title=f"OneLife v5 | tick {u.year} | cells {len(cells)} | largest colony {u.snapshot()['largest_group']}")
        ax.set_box_aspect((c.width,c.height,c.depth+1.7))
        ax.legend(loc="upper right")
        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()

    def finish(self,u):
        if self.plt.fignum_exists(self.fig.number):
            self.update(u,True)
            self.plt.ioff()
            self.plt.show()
