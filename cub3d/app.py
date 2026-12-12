import tkinter as tk
from time import perf_counter

from PIL import Image, ImageTk

from .render import Renderer
from .scene import Scene


class App:
    def __init__(self, scene: Scene, width: int, height: int, minimap: bool = False) -> None:
        self.scene = scene
        self.renderer = Renderer(scene)
        self.width, self.height = width, height
        self.minimap = minimap
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            raise RuntimeError(f"не удалось открыть окно: {exc}") from exc
        self.root.resizable(False, False)
        self.label = tk.Label(self.root, borderwidth=0)
        self.label.pack()
        self.keys: set[str] = set()
        self.root.bind("<KeyPress>", self.key_down)
        self.root.bind("<KeyRelease>", self.key_up)
        self.root.bind("<FocusOut>", lambda event: self.keys.clear())
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.last = perf_counter()
        self.photo: ImageTk.PhotoImage | None = None

    def key_down(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        if key == "escape":
            self.root.destroy()
            return
        if key == "m" and key not in self.keys:
            self.minimap = not self.minimap
        self.keys.add(key)

    def key_up(self, event: tk.Event) -> None:
        self.keys.discard(event.keysym.lower())

    def tick(self) -> None:
        now = perf_counter()
        dt = min(now - self.last, 0.1)
        self.last = now
        player = self.scene.player
        player.rotate(1.8 * (int("right" in self.keys) - int("left" in self.keys)) * dt)
        player.move(
            self.scene.grid,
            2.5 * (int("w" in self.keys) - int("s" in self.keys)),
            2.5 * (int("d" in self.keys) - int("a" in self.keys)),
            dt,
        )
        frame = self.renderer.render(self.width, self.height, self.minimap)
        self.photo = ImageTk.PhotoImage(Image.fromarray(frame))
        self.label.configure(image=self.photo)
        self.root.title(f"cub3D | {1 / max(dt, 0.001):.0f} FPS")
        self.root.after(1, self.tick)

    def run(self) -> None:
        self.tick()
        self.root.mainloop()
