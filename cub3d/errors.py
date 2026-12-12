class CubError(Exception):
    """Базовая ошибка программы."""


class SceneFormatError(CubError):
    """Ошибка формата карты."""
