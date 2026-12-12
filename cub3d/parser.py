from pathlib import Path

from PIL import Image

from .errors import SceneFormatError
from .scene import Color, Map, Player, Scene

KEYS = {"NO", "SO", "WE", "EA", "F", "C"}
DIRECTIONS = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}


def parse_color(value: str, line: int) -> Color:
    try:
        a, b, c = map(int, value.split(","))
    except ValueError as exc:
        raise SceneFormatError(f"строка {line}: нужен цвет RGB") from exc
    if not all(0 <= n <= 255 for n in (a, b, c)):
        raise SceneFormatError(f"строка {line}: цвет вне диапазона 0..255")
    return a, b, c


def parse_scene_text(text: str, directory: Path = Path(".")) -> Scene:
    headers: dict[str, str] = {}
    textures: dict[str, Path] = {}
    colors: dict[str, Color] = {}
    rows: list[str] = []
    first_line = 0
    for number, line in enumerate(text.splitlines(), 1):
        if rows:
            rows.append(line)
            continue
        if not line.strip():
            continue
        parts = line.split(maxsplit=1)
        key = parts[0]
        if key in KEYS:
            if key in headers or len(parts) != 2:
                raise SceneFormatError(f"строка {number}: повтор или пустое поле {key}")
            value = parts[1].strip()
            headers[key] = value
            if key in ("F", "C"):
                colors[key] = parse_color(value, number)
            else:
                path = Path(value)
                if not path.is_file():
                    path = directory / path
                if not path.is_file() or path.suffix.lower() != ".png":
                    raise SceneFormatError(
                        f"строка {number}: текстура не найдена или не PNG: {value}"
                    )
                try:
                    with Image.open(path) as image:
                        if image.format != "PNG":
                            raise ValueError("не PNG")
                        image.verify()
                except (OSError, ValueError) as exc:
                    raise SceneFormatError(f"строка {number}: повреждена текстура {value}") from exc
                textures[key] = path
        elif set(headers) == KEYS:
            first_line = number
            rows.append(line)
        else:
            raise SceneFormatError(f"строка {number}: ожидаются шесть элементов перед картой")
    while rows and not rows[-1].strip():
        rows.pop()
    if set(headers) != KEYS or not rows:
        raise SceneFormatError("не хватает элементов или карты")
    width = max(map(len, rows))
    cells = [row.ljust(width) for row in rows]
    player = None
    for y, row in enumerate(cells):
        if not row.strip():
            raise SceneFormatError(f"строка {first_line + y}: пустая строка внутри карты")
        for x, ch in enumerate(row):
            where = f"строка {first_line + y}, колонка {x + 1}"
            if ch not in "01 NSEW":
                raise SceneFormatError(f"{where}: недопустимый символ {ch!r}")
            if ch in DIRECTIONS:
                if player is not None:
                    raise SceneFormatError(f"{where}: второй игрок")
                dx, dy = DIRECTIONS[ch]
                player = Player(x + 0.5, y + 0.5, dx, dy)
                cells[y] = cells[y][:x] + "0" + cells[y][x + 1 :]
            if ch == "0" or ch in DIRECTIONS:
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        nx, ny = x + a, y + b
                        if not (0 <= nx < width and 0 <= ny < len(cells)) or cells[ny][nx] == " ":
                            raise SceneFormatError(f"{where}: карта не замкнута")
    if player is None:
        raise SceneFormatError("нет игрока")
    return Scene(Map(cells), player, textures, colors["F"], colors["C"])


def parse_scene(path: str | Path) -> Scene:
    path = Path(path)
    if path.suffix != ".cub":
        raise SceneFormatError("ожидается файл .cub")
    return parse_scene_text(path.read_text(encoding="utf-8"), path.parent)
