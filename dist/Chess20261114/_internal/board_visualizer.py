"""
Визуализатор шахматной доски.
Рисует доску, фигуры и подсветку на одном Canvas.
"""
import tkinter as tk
from typing import Dict, Iterable, Optional, Set, Tuple

from .pieces import Color, PieceSymbols


class BoardVisualizer:
    """Отрисовка шахматной доски на одном Canvas."""

    CELL_SIZE = 100
    BOARD_SIZE = 8
    BOARD_PIXELS = CELL_SIZE * BOARD_SIZE

    LIGHT_SQUARE = '#b8c6d9'
    DARK_SQUARE = '#4a5f7e'
    FRAME_BG = '#2d3e50'
    FRAME_BORDER = '#4a6fa5'
    PIECE_COLOR = '#101820'
    PIECE_HALO = '#ffffff'
    SELECTION_COLOR = '#f0c040'
    TARGET_COLOR = '#2e8b57'
    CHECK_COLOR = '#d9534f'

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self.cell_size = self.CELL_SIZE
        self.board_size = self.BOARD_SIZE

        self.last_move: Optional[Tuple[int, int]] = None
        self.selected_square: Optional[int] = None
        self.legal_targets: Set[int] = set()
        self.check_square: Optional[int] = None

        self.piece_font = ('Segoe UI Symbol', 56)

        self.board_frame = tk.Frame(
            parent,
            bg=self.FRAME_BG,
            highlightthickness=2,
            highlightbackground=self.FRAME_BORDER,
        )
        self.board_frame.pack(side=tk.TOP, padx=25, pady=(10, 0))
        self.board_frame.pack_propagate(False)
        self.board_frame.configure(
            width=self.BOARD_PIXELS + 10,
            height=self.BOARD_PIXELS + 10,
        )

        self.canvas = tk.Canvas(
            self.board_frame,
            width=self.BOARD_PIXELS,
            height=self.BOARD_PIXELS,
            bg=self.FRAME_BG,
            highlightthickness=0,
        )
        self.canvas.place(x=5, y=5)

    # --- Координаты ---

    def square_to_xy(self, square: int) -> Tuple[int, int]:
        """Клетка python-chess (0..63) -> левый верхний угол на экране."""
        file = square % self.BOARD_SIZE
        rank = square // self.BOARD_SIZE
        return file * self.CELL_SIZE, (self.BOARD_SIZE - 1 - rank) * self.CELL_SIZE

    def xy_to_square(self, x: int, y: int) -> Optional[int]:
        """Координаты клика на Canvas -> клетка python-chess (0..63)."""
        file = int(x // self.CELL_SIZE)
        screen_row = int(y // self.CELL_SIZE)
        if not (0 <= file < self.BOARD_SIZE and 0 <= screen_row < self.BOARD_SIZE):
            return None
        rank = self.BOARD_SIZE - 1 - screen_row
        return rank * self.BOARD_SIZE + file

    def _fen_coord_to_grid(self, fen_coord: int) -> Tuple[int, int]:
        """Совместимость: клетка -> (экранная строка, столбец)."""
        return (
            self.BOARD_SIZE - 1 - fen_coord // self.BOARD_SIZE,
            fen_coord % self.BOARD_SIZE,
        )

    def _grid_to_fen_coord(self, grid_coords: Tuple[int, int]) -> int:
        """Совместимость: (экранная строка, столбец) -> клетка."""
        screen_row, col = grid_coords
        rank = self.BOARD_SIZE - 1 - screen_row
        return rank * self.BOARD_SIZE + col

    def get_grid_coords_from_fen(self, fen_coord: int) -> Tuple[int, int]:
        return self._fen_coord_to_grid(fen_coord)

    def get_fen_coords_from_grid(self, grid_coords: Tuple[int, int]) -> int:
        return self._grid_to_fen_coord(grid_coords)

    # --- Отрисовка ---

    def draw_board(self, pieces_data: Optional[Dict[int, dict]] = None):
        """Полностью перерисовать доску."""
        self.canvas.delete('all')
        self._draw_squares()
        if self.last_move:
            self._draw_move_highlight(*self.last_move)
        self._draw_pieces(pieces_data or {})
        if self.check_square is not None:
            self._draw_check_highlight(self.check_square)
        if self.selected_square is not None:
            self._draw_selection(self.selected_square)
        for target in sorted(self.legal_targets):
            self._draw_target(target)

    def _draw_squares(self):
        for rank in range(self.BOARD_SIZE):
            for file in range(self.BOARD_SIZE):
                x = file * self.CELL_SIZE
                y = (self.BOARD_SIZE - 1 - rank) * self.CELL_SIZE
                color = self._get_cell_color(file, rank)
                self.canvas.create_rectangle(
                    x,
                    y,
                    x + self.CELL_SIZE,
                    y + self.CELL_SIZE,
                    fill=color,
                    outline='',
                )

    def _get_cell_color(self, file: int, rank: int) -> str:
        """Цвет клетки. a1 (file=0, rank=0) — светлая, по требованию."""
        return self.LIGHT_SQUARE if (file + rank) % 2 == 0 else self.DARK_SQUARE

    def _draw_pieces(self, pieces_data: Dict[int, dict]):
        for square, data in pieces_data.items():
            x, y = self.square_to_xy(square)
            cx = x + self.CELL_SIZE // 2
            cy = y + self.CELL_SIZE // 2
            piece_type = int(data['piece_type'])
            color_value = int(data['color'])
            symbol = PieceSymbols.get_symbol(piece_type, Color(color_value))
            self._draw_piece_text(cx, cy, symbol)

    def _draw_piece_text(self, cx: int, cy: int, symbol: str):
        # Светлая подложка-контур, чтобы фигура читалась и на тёмных клетках.
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.canvas.create_text(
                cx + dx,
                cy + dy,
                text=symbol,
                font=self.piece_font,
                fill=self.PIECE_HALO,
                anchor='center',
            )
        self.canvas.create_text(
            cx,
            cy,
            text=symbol,
            font=self.piece_font,
            fill=self.PIECE_COLOR,
            anchor='center',
        )

    def _draw_move_highlight(self, from_sq: int, to_sq: int):
        for square in (from_sq, to_sq):
            x, y = self.square_to_xy(square)
            self.canvas.create_rectangle(
                x + 2,
                y + 2,
                x + self.CELL_SIZE - 2,
                y + self.CELL_SIZE - 2,
                outline=self.SELECTION_COLOR,
                width=3,
            )

    def _draw_selection(self, square: int):
        x, y = self.square_to_xy(square)
        self.canvas.create_rectangle(
            x + 2,
            y + 2,
            x + self.CELL_SIZE - 2,
            y + self.CELL_SIZE - 2,
            outline=self.SELECTION_COLOR,
            width=4,
        )

    def _draw_target(self, square: int):
        x, y = self.square_to_xy(square)
        cx = x + self.CELL_SIZE // 2
        cy = y + self.CELL_SIZE // 2
        self.canvas.create_oval(
            cx - 18,
            cy - 18,
            cx + 18,
            cy + 18,
            outline=self.TARGET_COLOR,
            width=4,
        )

    def _draw_check_highlight(self, square: int):
        x, y = self.square_to_xy(square)
        self.canvas.create_rectangle(
            x + 2,
            y + 2,
            x + self.CELL_SIZE - 2,
            y + self.CELL_SIZE - 2,
            outline=self.CHECK_COLOR,
            width=4,
        )

    # --- Обновление состояния подсветки ---

    def set_last_move(self, from_sq: int, to_sq: int):
        self.last_move = (from_sq, to_sq)

    def clear_last_move(self):
        self.last_move = None

    def set_selection(self, square: Optional[int], targets: Iterable[int] = ()):
        self.selected_square = square
        self.legal_targets = set(targets)

    def set_check_square(self, square: Optional[int]):
        self.check_square = square

    def draw_move_indicator(self, from_sq: int, to_sq: int):
        """Совместимость со старым API: запомнить и подсветить последний ход."""
        self.set_last_move(from_sq, to_sq)
        self._draw_move_highlight(from_sq, to_sq)
