"""
Главный файл запуска игры в шахматы.

Предпочтительный запуск:
    python -m Chess20261114
    python -m Chess20261114.main

Также поддерживается прямой запуск:
    python Chess20261114/main.py
"""
import sys
from pathlib import Path

if __package__ in (None, ""):
    # Прямой запуск файла: добавляем корень проекта, чтобы пакет был импортируем.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from Chess20261114.ui_controller import ChessApp
else:
    from .ui_controller import ChessApp


def main() -> int:
    """Запустить приложение. Возвращает код завершения."""
    app = ChessApp()
    return 0 if app.run() else 1


if __name__ == "__main__":
    sys.exit(main())
