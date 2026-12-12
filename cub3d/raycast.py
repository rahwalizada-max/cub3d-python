from dataclasses import dataclass
from math import floor, inf

from .errors import CubError
from .scene import Map, Player


@dataclass
class Hit:
    distance: float
    side: int
    wall_x: float
    facing: str
    map_x: int
    map_y: int


def camera_x(column: int, width: int) -> float:
    return 2 * column / width - 1


def ray_direction(player: Player, cam_x: float) -> tuple[float, float]:
    px, py = player.plane
    return player.dx + px * cam_x, player.dy + py * cam_x


def wall_facing(side: int, ray_x: float, ray_y: float) -> str:
    if side == 0:
        return "EA" if ray_x > 0 else "WE"
    return "SO" if ray_y > 0 else "NO"


def texture_x(wall_x: float, facing: str, width: int = 64) -> int:
    x = min(width - 1, max(0, int(wall_x * width)))
    return width - 1 - x if facing in ("SO", "WE") else x


def cast_ray(grid: Map, player: Player, ray_x: float, ray_y: float) -> Hit:
    if ray_x == ray_y == 0:
        raise CubError("нулевой луч")
    mx, my = int(player.x), int(player.y)
    dx = abs(1 / ray_x) if ray_x else inf
    dy = abs(1 / ray_y) if ray_y else inf
    sx, sy = (-1 if ray_x < 0 else 1), (-1 if ray_y < 0 else 1)
    tx = (player.x - mx if sx < 0 else mx + 1 - player.x) * dx if ray_x else inf
    ty = (player.y - my if sy < 0 else my + 1 - player.y) * dy if ray_y else inf
    for _ in range(2 * (grid.width + grid.height)):
        if tx < ty:
            distance, side = tx, 0
            tx += dx
            mx += sx
        else:
            distance, side = ty, 1
            ty += dy
            my += sy
        if grid.blocking(mx, my):
            if not (0 <= mx < grid.width and 0 <= my < grid.height) or grid.cells[my][mx] != "1":
                raise CubError("луч вышел за пределы карты")
            hit = player.y + distance * ray_y if side == 0 else player.x + distance * ray_x
            return Hit(distance, side, hit - floor(hit), wall_facing(side, ray_x, ray_y), mx, my)
    raise CubError("слишком много шагов DDA")
