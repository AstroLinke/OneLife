"""Optional v6 native live 3D view, with water boundary and bonded groups."""
import matplotlib.pyplot as plt

class Viewer:
    def __init__(self,u):
        plt.ion()
        self.fig=plt.figure(figsize=(9,7))
        self.ax=self.fig.add_subplot(111,projection="3d")
        self.update(u,True)

    def update(self,u,force=False):
        if not plt.fignum_exists(self.fig.number) or (not force and u.year%20):
            return
        ax=self.ax
        ax.clear()
        cfg=u.config
        cells=list(u.cells.values())
        if cells:
            xyz=list(zip(*(u.coords(c.pos) for c in cells)))
            ax.scatter(*xyz,c=["#eab308" if u._sunlit(c.pos) else "#64748b" for c in cells],s=18)
            for c in cells:
                for cid in c.bonds:
                    if cid>c.id:
                        ax.plot(*zip(u.coords(c.pos),u.coords(u.cells[cid].pos)),color="#8b5cf6",linewidth=1)
        z=u.waterline-.5
        ax.plot([-.5,cfg.width-.5,cfg.width-.5,-.5,-.5],[-.5,-.5,cfg.height-.5,cfg.height-.5,-.5],[z]*5,color="#38bdf8")
        ax.set(xlim=(-.5,cfg.width-.5),ylim=(-.5,cfg.height-.5),zlim=(-.5,cfg.depth-.5),xlabel="X",ylabel="Y",zlabel="Z",title=f"OneLife v6 | tick {u.year} | cells {len(cells)} | light / water boundary")
        ax.set_box_aspect((cfg.width,cfg.height,cfg.depth))
        self.fig.canvas.draw_idle()
        plt.pause(.001)

    def finish(self,u):
        if plt.fignum_exists(self.fig.number):
            self.update(u,True)
            plt.ioff()
            plt.show()
