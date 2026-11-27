"""
Скрипт установки и сборки игры в шахматы.

setup.py лежит внутри пакета, поэтому перед вызовом setuptools
рабочая директория переключается на корень проекта.
"""
import os
import re
from pathlib import Path

from setuptools import find_packages, setup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def get_version() -> str:
    """Извлечь версию из __init__.py."""
    init_file = HERE / "__init__.py"
    text = init_file.read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE)
    if not match:
        raise RuntimeError(f"Не удалось найти version в {init_file}")
    return match.group(1)


def main() -> None:
    """Настроить пакет."""
    if Path.cwd() != ROOT:
        os.chdir(ROOT)

    setup(
        name="Chess20261114",
        version=get_version(),
        description="Игра в шахматы с классическим GUI на Python и tkinter",
        author="Developer",
        python_requires=">=3.8",
        packages=find_packages(include=["Chess20261114", "Chess20261114.*"]),
        package_dir={"": "."},
        install_requires=["python-chess>=1.10"],
        entry_points={
            "gui_scripts": [
                "chess20261114=Chess20261114.main:main",
            ],
        },
    )


if __name__ == "__main__":
    main()
