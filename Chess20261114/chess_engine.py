"""
Логический движок шахмат.

Тонкая обёртка над python-chess: ходы, взятия, история в SAN и отмена
одного полухода. Состояние доски — единственный источник истины.
"""
from typing import Dict, List, Optional, Set

import chess

from .pieces import PieceSymbols


class ChessEngine:
    """Обёртка над chess.Board с учётом взятых фигур и истории ходов."""

    def __init__(self):
        self.board: Optional[chess.Board] = None
        self.move_history: List[str] = []
        self.white_captured: int = 0  # Белые взяли столько чёрных фигур
        self.black_captured: int = 0  # Чёрные взяли столько белых фигур
        self.captured_pieces: List[chess.Piece] = []
        self._capture_history: List[Optional[chess.Piece]] = []

    def initialize(self):
        """Начать новую партию с начальной расстановкой."""
        self.board = chess.Board()
        self.move_history.clear()
        self.white_captured = 0
        self.black_captured = 0
        self.captured_pieces.clear()
        self._capture_history.clear()

    @property
    def turn(self) -> chess.Color:
        """Цвет, который ходит сейчас. Источник истины — доска."""
        return self.board.turn if self.board is not None else chess.WHITE

    @property
    def is_game_over(self) -> bool:
        """Закончена ли партия: мат, пат или ничья."""
        return self.board is not None and self.board.is_game_over(claim_draw=True)

    def make_move(self, from_sq: int, to_sq: int,
                  promotion: Optional[int] = None) -> bool:
        """
        Сделать ход.

        Args:
            from_sq: начальная клетка (0-63).
            to_sq: конечная клетка (0-63).
            promotion: тип фигуры при превращении пешки.

        Returns:
            True, если ход легален и выполнен; иначе False без изменения доски.
        """
        if self.board is None or self.is_game_over:
            return False

        move = chess.Move(from_sq, to_sq, promotion=promotion)
        if not self.board.is_legal(move):
            return False

        # Взятая фигура и SAN определяются до изменения доски.
        captured = self._get_captured_piece(move)
        san = self.board.san(move)

        self.board.push(move)
        self.move_history.append(san)
        self._capture_history.append(captured)

        if captured is not None:
            self.captured_pieces.append(captured)
            if captured.color == chess.WHITE:
                self.black_captured += 1
            else:
                self.white_captured += 1

        return True

    def undo_move(self) -> bool:
        """
        Отменить последний полуход.

        Returns:
            True, если был ход для отмены; иначе False.
        """
        if self.board is None or not self.move_history:
            return False

        captured = self._capture_history.pop()
        if captured is not None:
            self.captured_pieces.pop()
            if captured.color == chess.WHITE:
                self.black_captured = max(0, self.black_captured - 1)
            else:
                self.white_captured = max(0, self.white_captured - 1)

        self.board.pop()
        self.move_history.pop()
        return True

    def legal_targets(self, from_sq: int) -> Set[int]:
        """Клетки, куда легально может пойти фигура с from_sq."""
        if self.board is None:
            return set()
        return {
            move.to_square
            for move in self.board.legal_moves
            if move.from_square == from_sq
        }

    def is_promotion_move(self, from_sq: int, to_sq: int) -> bool:
        """Требуется ли выбор фигуры при превращении пешки."""
        if self.board is None:
            return False
        return any(
            move.from_square == from_sq
            and move.to_square == to_sq
            and move.promotion is not None
            for move in self.board.legal_moves
        )

    def pieces_data(self) -> Dict[int, dict]:
        """Данные о фигурах: клетка -> {piece_type, color}."""
        if self.board is None:
            return {}
        return {
            square: {
                'piece_type': piece.piece_type,
                'color': 1 if piece.color == chess.WHITE else 2,
            }
            for square, piece in self.board.piece_map().items()
        }

    def captured_score(self, color: chess.Color) -> int:
        """Стоимость фигур, взятых стороной color."""
        return sum(
            PieceSymbols.get_value(piece.piece_type)
            for piece in self.captured_pieces
            if piece.color != color
        )

    def _get_captured_piece(self, move: chess.Move) -> Optional[chess.Piece]:
        """Вернуть взятую фигуру для хода, учитывая взятие на проходе."""
        if not self.board.is_capture(move):
            return None
        if self.board.is_en_passant(move):
            square = chess.square(
                chess.square_file(move.to_square),
                chess.square_rank(move.from_square),
            )
        else:
            square = move.to_square
        return self.board.piece_at(square)
