"""
Шахматные фигуры: типы, цвета, символы и стоимость.
"""
from enum import IntEnum


class PieceType(IntEnum):
    """Типы фигур. Значения совпадают с python-chess."""
    PAWN = 1
    KNIGHT = 2
    BISHOP = 3
    ROOK = 4
    QUEEN = 5
    KING = 6


class Color(IntEnum):
    """Цвет фигур."""
    WHITE = 1
    BLACK = 2


class PieceSymbols:
    """Символы, названия и стоимость фигур."""

    SYMBOLS = {
        (PieceType.PAWN, Color.WHITE): '♙',
        (PieceType.PAWN, Color.BLACK): '♟',
        (PieceType.KNIGHT, Color.WHITE): '♘',
        (PieceType.KNIGHT, Color.BLACK): '♞',
        (PieceType.BISHOP, Color.WHITE): '♗',
        (PieceType.BISHOP, Color.BLACK): '♝',
        (PieceType.ROOK, Color.WHITE): '♖',
        (PieceType.ROOK, Color.BLACK): '♜',
        (PieceType.QUEEN, Color.WHITE): '♕',
        (PieceType.QUEEN, Color.BLACK): '♛',
        (PieceType.KING, Color.WHITE): '♔',
        (PieceType.KING, Color.BLACK): '♚',
    }

    NAMES = {
        (PieceType.PAWN, Color.WHITE): 'Белая пешка',
        (PieceType.PAWN, Color.BLACK): 'Чёрная пешка',
        (PieceType.KNIGHT, Color.WHITE): 'Белый конь',
        (PieceType.KNIGHT, Color.BLACK): 'Чёрный конь',
        (PieceType.BISHOP, Color.WHITE): 'Белый слон',
        (PieceType.BISHOP, Color.BLACK): 'Чёрный слон',
        (PieceType.ROOK, Color.WHITE): 'Белая ладья',
        (PieceType.ROOK, Color.BLACK): 'Чёрная ладья',
        (PieceType.QUEEN, Color.WHITE): 'Белый ферзь',
        (PieceType.QUEEN, Color.BLACK): 'Чёрный ферзь',
        (PieceType.KING, Color.WHITE): 'Белый король',
        (PieceType.KING, Color.BLACK): 'Чёрный король',
    }

    SHORT_NAMES = {
        PieceType.PAWN: 'п',
        PieceType.KNIGHT: 'К',
        PieceType.BISHOP: 'С',
        PieceType.ROOK: 'Л',
        PieceType.QUEEN: 'Ф',
        PieceType.KING: 'Кр',
    }

    # Условная стоимость фигуры в пешках. Король не оценивается.
    VALUES = {
        PieceType.PAWN: 1,
        PieceType.KNIGHT: 3,
        PieceType.BISHOP: 3,
        PieceType.ROOK: 5,
        PieceType.QUEEN: 9,
        PieceType.KING: 0,
    }

    @staticmethod
    def get_symbol(piece_type: PieceType, color: Color) -> str:
        """Символ фигуры для отображения."""
        return PieceSymbols.SYMBOLS.get((piece_type, color), '?')

    @staticmethod
    def get_text_name(piece_type: PieceType, color: Color) -> str:
        """Полное название фигуры на русском."""
        return PieceSymbols.NAMES.get((piece_type, color), 'Фигура')

    @staticmethod
    def get_short_name(piece_type: PieceType) -> str:
        """Короткое обозначение фигуры для записи хода."""
        return PieceSymbols.SHORT_NAMES.get(piece_type, '?')

    @staticmethod
    def get_value(piece_type: PieceType) -> int:
        """Стоимость фигуры в пешках."""
        return PieceSymbols.VALUES.get(piece_type, 0)
