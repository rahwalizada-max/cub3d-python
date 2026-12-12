import argparse
import sys

from cub3d.errors import CubError
from cub3d.parser import parse_scene


def main() -> int:
    parser = argparse.ArgumentParser(description="cub3D — игра от первого лица")
    parser.add_argument("scene")
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=600)
    parser.add_argument("--minimap", action="store_true")
    args = parser.parse_args()
    if min(args.width, args.height) <= 0:
        parser.error("размеры должны быть положительными")
    try:
        scene = parse_scene(args.scene)
        from cub3d.app import App

        App(scene, args.width, args.height, args.minimap).run()
    except (CubError, OSError, ValueError, RuntimeError) as exc:
        print(f"Error\n{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
