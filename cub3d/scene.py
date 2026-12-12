from dataclasses import dataclass
from math import ceil, cos, radians, sin, tan
from pathlib import Path

Color = tuple[int, int, int]
FOV = tan(radians(66) / 2)


@dataclass
class Map:
    cells: list[str]

    @property
    def width(self) -> int:
        return len(self.cells[0])

    @property
    def height(self) -> int:
        return len(self.cells)

    def blocking(self, x: int, y: int) -> bool:
        return not (0 <= x < self.width and 0 <= y < self.height) or self.cells[y][x] != "0"


@dataclass
class Player:
    x: float
    y: float
    dx: float
    dy: float

    @property
    def plane(self) -> tuple[float, float]:
        return -self.dy * FOV, self.dx * FOV

    def rotate(self, angle: float) -> None:
        c, s = cos(angle), sin(angle)
        self.dx, self.dy = self.dx * c - self.dy * s, self.dx * s + self.dy * c

    def move(self, grid: Map, forward: float, strafe: float, dt: float) -> None:
        # Дробим длинное движение, чтобы не перескочить стену.
        vx = (self.dx * forward - self.dy * strafe) * dt
        vy = (self.dy * forward + self.dx * strafe) * dt
        steps = max(1, ceil(max(abs(vx), abs(vy)) / 0.1))
        vx, vy = vx / steps, vy / steps

        def free(x: float, y: float) -> bool:
            return all(
                not grid.blocking(int(x + a), int(y + b)) for a in (-0.2, 0.2) for b in (-0.2, 0.2)
            )

        for _ in range(steps):
            if free(self.x + vx, self.y):
                self.x += vx
            if free(self.x, self.y + vy):
                self.y += vy


@dataclass
class Scene:
    grid: Map
    player: Player
    textures: dict[str, Path]
    floor: Color
    ceiling: Color
