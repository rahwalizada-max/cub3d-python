import numpy as np
from numpy.typing import NDArray
from PIL import Image

from .raycast import camera_x, cast_ray, ray_direction, texture_x
from .scene import Scene

Pixels = NDArray[np.uint8]


class Renderer:
    def __init__(self, scene: Scene) -> None:
        self.scene = scene
        self.textures: dict[str, Pixels] = {}
        for key, path in scene.textures.items():
            with Image.open(path) as image:
                self.textures[key] = np.asarray(image.convert("RGB").resize((64, 64)))

    def render(self, width: int = 960, height: int = 600, minimap: bool = False) -> Pixels:
        scene = self.scene
        frame = np.empty((height, width, 3), dtype=np.uint8)
        frame[: height // 2] = scene.ceiling
        frame[height // 2 :] = scene.floor
        # Один луч и один столбец текстуры на столбец экрана.
        for x in range(width):
            ray = ray_direction(scene.player, camera_x(x, width))
            hit = cast_ray(scene.grid, scene.player, *ray)
            h = height / max(hit.distance, 0.0001)
            top = (height - h) / 2
            start, end = max(0, int(top)), min(height, int(top + h))
            if end <= start:
                continue
            tx = texture_x(hit.wall_x, hit.facing)
            # Векторное чтение столбца вместо цикла по пикселям.
            ty = np.clip(((np.arange(start, end) - top) * 64 / h).astype(int), 0, 63)
            frame[start:end, x] = self.textures[hit.facing][ty, tx]
        if minimap:
            self.draw_minimap(frame)
        return frame

    def draw_minimap(self, frame: Pixels) -> None:
        grid, player = self.scene.grid, self.scene.player
        scale = max(
            1,
            min(
                8,
                (frame.shape[1] // 4 - 12) // grid.width,
                (frame.shape[0] // 3 - 12) // grid.height,
            ),
        )
        for y, row in enumerate(grid.cells):
            for x, cell in enumerate(row):
                color = (90, 110, 125) if cell == "1" else (24, 33, 40)
                frame[8 + y * scale : 8 + (y + 1) * scale, 8 + x * scale : 8 + (x + 1) * scale] = (
                    color
                )
        px, py = 8 + int(player.x * scale), 8 + int(player.y * scale)
        frame[max(0, py - 2) : py + 3, max(0, px - 2) : px + 3] = (255, 215, 70)
        plane_x, plane_y = player.plane
        for sign in (-1, 1):
            for t in np.linspace(0, 2 * scale, 16):
                x = int(px + t * (player.dx + sign * plane_x))
                y = int(py + t * (player.dy + sign * plane_y))
                if 0 <= x < frame.shape[1] and 0 <= y < frame.shape[0]:
                    frame[y, x] = (255, 215, 70)
