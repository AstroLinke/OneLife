"""Optional native live 3D viewer. Closing the window disables rendering."""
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
            colors = [cell.energy/cell.t[1] for cell in cells]
            ax.scatter(*positions,c=colors,cmap="viridis",vmin=0,vmax=1,s=32)
        ax.set(xlim=(-.5,c.width-.5),ylim=(-.5,c.height-.5),zlim=(-.5,c.depth-.5),
               xlabel="X",ylabel="Y",zlabel="Z",
               title=f"OneLife v3 | tick {u.year} | cells {len(cells)} | mating births {u.sexual}")
        ax.set_box_aspect((c.width,c.height,c.depth))
        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()

    def finish(self,u):
        if self.plt.fignum_exists(self.fig.number):
            self.update(u,True)
            self.plt.ioff()
            self.plt.show()
