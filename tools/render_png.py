import sys
from pathlib import Path
from time import perf_counter

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cub3d.parser import parse_scene
from cub3d.render import Renderer

if __name__ == "__main__":
    renderer = Renderer(parse_scene(sys.argv[1]))
    times = []
    for _ in range(12):
        start = perf_counter()
        frame = renderer.render()
        times.append(perf_counter() - start)
    Image.fromarray(frame).save(sys.argv[2])
    mean = sum(times[2:]) / 10
    print(f"{mean * 1000:.2f} мс/кадр; {1 / mean:.1f} FPS (без окна)")
