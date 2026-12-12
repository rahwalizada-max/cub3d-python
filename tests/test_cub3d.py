from math import isclose, pi
from pathlib import Path

import numpy as np
import pytest

from cub3d.errors import SceneFormatError
from cub3d.parser import parse_color, parse_scene
from cub3d.raycast import camera_x, cast_ray, ray_direction, texture_x
from cub3d.render import Renderer
from cub3d.scene import FOV, Map, Player


@pytest.mark.parametrize(
    "filename, expected",
    [
        ("bad_color.cub", "строка 6: цвет вне диапазона"),
        ("bad_symbol.cub", "строка 11, колонка 4: недопустимый символ"),
        ("duplicate.cub", "строка 2: повтор или пустое поле NO"),
        ("missing_texture.cub", "строка 1: текстура не найдена"),
        ("no_player.cub", "нет игрока"),
        ("open_edge.cub", "строка 9, колонка 1: карта не замкнута"),
        ("open_space.cub", "строка 10, колонка 3: карта не замкнута"),
        ("two_players.cub", "строка 12, колонка 5: второй игрок"),
    ],
)
def test_bad_maps(filename: str, expected: str) -> None:
    with pytest.raises(SceneFormatError) as error:
        parse_scene(Path("maps/bad") / filename)
    assert expected in str(error.value)


def test_parse():
    s = parse_scene("maps/simple.cub")
    assert (s.player.x, s.player.y) == (4.5, 3.5)
    assert (s.player.dx, s.player.dy) == (0, -1)
    assert s.grid.cells[3][4] == "0"
    assert len(s.textures) == 4
    assert s.floor == (60, 60, 70)


def test_irregular():
    s = parse_scene("maps/irregular.cub")
    assert len({len(row) for row in s.grid.cells}) == 1


def test_color():
    assert parse_color(" 0, 100, 255", 1) == (0, 100, 255)


def test_camera():
    p = Player(1.5, 1.5, 0, -1)
    assert camera_x(0, 960) == -1
    assert camera_x(480, 960) == 0
    assert ray_direction(p, 0) == (0, -1)
    assert ray_direction(p, -1) == (-FOV, -1)


@pytest.mark.parametrize(
    "ray, facing", [((1, 0), "EA"), ((-1, 0), "WE"), ((0, 1), "SO"), ((0, -1), "NO")]
)
def test_dda(ray, facing):
    grid = Map(["11111", "10001", "10001", "10001", "11111"])
    hit = cast_ray(grid, Player(2.5, 2.5, 1, 0), *ray)
    assert hit.facing == facing
    assert hit.distance == 1.5
    assert hit.wall_x == 0.5


def test_perpendicular_distance():
    grid = Map(["11111", "10001", "10001", "10001", "11111"])
    p = Player(2.5, 2.5, 0, -1)
    assert cast_ray(grid, p, 0.5, -1).distance == cast_ray(grid, p, 0, -1).distance


@pytest.mark.parametrize("facing, expected", [("SO", 47), ("WE", 47), ("EA", 16), ("NO", 16)])
def test_texture(facing, expected):
    assert texture_x(0.25, facing) == expected


def test_rotation():
    p = Player(1.5, 1.5, 0, -1)
    p.rotate(pi / 2)
    assert isclose(p.dx, 1)
    assert abs(p.dy) < 1e-10
    assert abs(p.dx * p.plane[0] + p.dy * p.plane[1]) < 1e-10


def test_collision():
    grid = Map(["11111", "10001", "10001", "11111"])
    p = Player(1.5, 1.5, 0, -1)
    p.move(grid, 20, 2, 1)
    assert p.y >= 1.2 - 1e-10
    assert p.x > 1.5


def test_dt():
    grid = Map(["111111", "100001", "100001", "111111"])
    p, q = Player(1.5, 1.5, 1, 0), Player(1.5, 1.5, 1, 0)
    p.move(grid, 1, 0, 1)
    for _ in range(10):
        q.move(grid, 1, 0, 0.1)
    assert isclose(p.x, q.x)


def test_frame():
    s = parse_scene("maps/simple.cub")
    frame = Renderer(s).render(160, 100)
    assert frame.shape == (100, 160, 3)
    assert frame.dtype == np.uint8
    assert np.array_equal(frame[0, 80], s.ceiling)
    assert np.array_equal(frame[-1, 80], s.floor)


@pytest.mark.parametrize(
    "value",
    ["256,0,0", "-1,0,0", "1,2", "abc,0,0", "1,2,3,4"],
)
def test_invalid_colors(value: str) -> None:
    with pytest.raises(SceneFormatError):
        parse_color(value, 7)


def test_reordered_map() -> None:
    original = parse_scene("maps/simple.cub")
    reordered = parse_scene("maps/reordered.cub")

    assert reordered.floor == original.floor
    assert reordered.ceiling == original.ceiling
    assert reordered.textures == original.textures
    assert reordered.grid.cells == original.grid.cells
    assert reordered.player.x == original.player.x
    assert reordered.player.y == original.player.y


def test_full_rotation() -> None:
    p = Player(1.5, 1.5, 0, -1)
    original_plane = tuple(p.plane)

    p.rotate(2 * pi)

    assert (p.dx, p.dy) == pytest.approx((0, -1))
    assert p.plane == pytest.approx(original_plane)


def test_forward_and_sideways_movement() -> None:
    grid = Map(
        [
            "111111",
            "100001",
            "100001",
            "100001",
            "100001",
            "111111",
        ]
    )

    p = Player(2.5, 2.5, 0, -1)

    p.move(grid, 1, 0, 0.1)
    assert p.y < 2.5
    assert isclose(p.x, 2.5)

    old_y = p.y
    p.move(grid, 0, 1, 0.1)
    assert p.x > 2.5
    assert isclose(p.y, old_y)


@pytest.mark.parametrize(
    "dx, dy",
    [(0, -1), (0, 1), (1, 0), (-1, 0)],
)
def test_player_directions(dx: int, dy: int) -> None:
    p = Player(2.5, 2.5, dx, dy)

    assert (p.dx, p.dy) == (dx, dy)
    assert isclose(p.dx**2 + p.dy**2, 1)
    assert abs(p.dx * p.plane[0] + p.dy * p.plane[1]) < 1e-10
