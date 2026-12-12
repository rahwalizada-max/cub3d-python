"""Замер времени между кадрами, включая обновление окна."""

import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cub3d.app import App
from cub3d.parser import parse_scene


class Benchmark(App):
    def run(self) -> None:
        self.times: list[float] = []
        self.previous = perf_counter()
        super().run()

    def tick(self) -> None:
        now = perf_counter()
        self.times.append(now - self.previous)
        self.previous = now
        if len(self.times) >= 102:
            self.root.destroy()
            mean = sum(self.times[2:]) / 100
            print(f"{mean * 1000:.2f} мс/кадр; {1 / mean:.2f} FPS")
            return
        super().tick()


if __name__ == "__main__":
    Benchmark(parse_scene("maps/maze.cub"), 960, 600, True).run()
