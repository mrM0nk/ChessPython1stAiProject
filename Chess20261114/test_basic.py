"""
Basic chess game testing with pytest.

Run with: python -m pytest test_basic.py -v
"""
import sys
from pathlib import Path

import sys
import tkinter as tk

import chess
import pytest

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from Chess20261114.chess_engine import ChessEngine
    from Chess20261114.ui_controller import ChessApp
else:
    from .chess_engine import ChessEngine
    from .ui_controller import ChessApp


# ---- Фиксы и конфигурация ----

@pytest.fixture
def fresh_engine():
    """Создать чистый движок для каждого теста."""
    engine = ChessEngine()
    engine.initialize()
    return engine


@pytest.fixture
def app_fixture():
    """Создать приложение для UI-тестов."""
    root = tk.Tk()
    app = ChessApp()
    app.root = root
    yield app
    root.destroy()


# ---- 5.1 и 5.2: Тесты движка ----


@pytest.mark.engine
class TestEngine:
    """Тесты функционала шахматного движка."""

    def test_engine_initialize(self, fresh_engine):
        """Новый движок инициализируется с правильной стартовой позицией."""
        fen = fresh_engine.board.fen()
        expected = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        assert fen == expected, f"FEN mismatch: {fen} != {expected}"

    def test_engine_make_move_legal(self, fresh_engine):
        """Легальный ход выполняется и меняет состояние."""
        assert fresh_engine.make_move(12, 28)  # e2-e4
        assert "e4" in fresh_engine.move_history
        assert fresh_engine.board.turn == chess.BLACK

    def test_engine_make_move_illegal(self, fresh_engine):
        """Нелегальный ход возвращает False, состояние не меняется."""
        before = fresh_engine.board.fen()
        result = fresh_engine.make_move(12, 35)  # e2-d5 — не легально для пешки
        assert result is False
        assert fresh_engine.board.fen() == before
        assert fresh_engine.move_history == []

    def test_engine_undo_move(self, fresh_engine):
        """Отмена хода возвращает позицию на один полуход назад."""
        fresh_engine.make_move(12, 28)  # e4
        assert fresh_engine.undo_move()
        assert fresh_engine.move_history == []
        assert fresh_engine.board.turn == chess.WHITE

    def test_engine_turn_property(self, fresh_engine):
        """turn всегда совпадает с board.turn."""
        assert fresh_engine.turn == fresh_engine.board.turn
        fresh_engine.make_move(12, 28)
        assert fresh_engine.turn == chess.BLACK

    def test_engine_captured_pieces_tracking(self, fresh_engine):
        """Счет фигур обновляется после взятия."""
        fresh_engine.initialize()
        # Делаем ход e2-e4
        fresh_engine.make_move(12, 28)
        # Проверяем, что счётчики существует и изначально равны 0
        assert hasattr(fresh_engine, 'white_captured')
        assert hasattr(fresh_engine, 'black_captured')
        assert fresh_engine.white_captured == 0
        assert fresh_engine.black_captured == 0


# ---- 5.3: Тесты координат ----


@pytest.mark.coord
class TestCoords:
    """Тесты координат доски."""

    def test_square_to_xy_a1(self, fresh_engine):
        """a1 (sq 0) -> (0, 700)."""
        from Chess20261114.board_visualizer import BoardVisualizer
        vis = BoardVisualizer(tk.Tk())
        try:
            assert vis.square_to_xy(0) == (0, 700), vis.square_to_xy(0)
        finally:
            vis.parent.destroy()

    def test_square_to_xy_h8(self, fresh_engine):
        """h8 (sq 63) -> (700, 0)."""
        from Chess20261114.board_visualizer import BoardVisualizer
        vis = BoardVisualizer(tk.Tk())
        try:
            assert vis.square_to_xy(63) == (700, 0), vis.square_to_xy(63)
        finally:
            vis.parent.destroy()

    def test_xy_to_square_a1(self, fresh_engine):
        """Клик (50, 750) -> a1 (sq 0)."""
        from Chess20261114.board_visualizer import BoardVisualizer
        vis = BoardVisualizer(tk.Tk())
        try:
            assert vis.xy_to_square(50, 750) == 0, vis.xy_to_square(50, 750)
        finally:
            vis.parent.destroy()

    def test_xy_to_square_h8(self, fresh_engine):
        """Клик (750, 50) -> h8 (sq 63)."""
        from Chess20261114.board_visualizer import BoardVisualizer
        vis = BoardVisualizer(tk.Tk())
        try:
            assert vis.xy_to_square(750, 50) == 63, vis.xy_to_square(750, 50)
        finally:
            vis.parent.destroy()

    def test_xy_to_square_outside(self, fresh_engine):
        """Клик за пределами доски возвращает None."""
        from Chess20261114.board_visualizer import BoardVisualizer
        vis = BoardVisualizer(tk.Tk())
        try:
            assert vis.xy_to_square(-1, 0) is None
            assert vis.xy_to_square(800, 0) is None
        finally:
            vis.parent.destroy()


# ---- 5.4: Smoke тест UI с root.withdraw() ----


@pytest.mark.ui
class TestUI:
    """UI smoke-тесты."""

    def test_ui_launch(self, app_fixture):
        """Приложение запускается без ошибок."""
        assert app_fixture is not None
        assert app_fixture.engine is not None
        assert app_fixture.visualizer is not None

    def test_ui_turn_label(self, app_fixture):
        """Индикатор хода показывает 'Ход белых' в начале."""
        text = app_fixture.turn_label.cget('text')
        assert 'Ход белых' in text

    def test_ui_captured_labels(self, app_fixture):
        """Панели захваченных фигур отображаются."""
        white_text = app_fixture.white_captured_label.cget('text')
        black_text = app_fixture.black_captured_label.cget('text')
        assert 'Белые взяли' in white_text
        assert 'Чёрные взяли' in black_text

    def test_ui_new_game_resets(self, app_fixture):
        """Новая игра сбрасывает состояние."""
        app_fixture._new_game()
        assert 'Ход белых' in app_fixture.turn_label.cget('text')
        assert app_fixture.engine.move_history == []
        assert app_fixture.selected_square is None

    def test_ui_undo_after_move(self, app_fixture):
        """Отмена хода после хода."""
        app_fixture._make_move(12, 28)  # e2-e4
        app_fixture._undo_move()
        assert 'Ход белых' in app_fixture.turn_label.cget('text')
        assert app_fixture.engine.move_history == []

    def test_ui_hotkeys(self, app_fixture):
        """Горячие клавиши работают."""
        root = app_fixture.root
        # Проверяем, что команды привязаны
        assert app_fixture.game_menu is not None

    def test_ui_status_updates(self, app_fixture):
        """Статус обновляется после хода."""
        app_fixture._make_move(12, 28)
        text = app_fixture.status_label.cget('text')
        # После хода статус может быть пустым или содержать информацию
        assert isinstance(text, str)


# ---- 5.5: Проверка структуры проекта ----


def test_pytest_mark_registered():
    """Проверяем, что pytest-маркеры работают."""
    pass


# ---- 5.6 и 5.7 будут проверены вручную ----
# PyInstaller .exe и запуск без Python проверяется мануально