"""
Контроллер пользовательского интерфейса.

Управляет окном, меню, доской, информационной панелью и историей ходов.
"""
import tkinter as tk
from tkinter import messagebox
from typing import List, Optional, Set

import chess

from .board_visualizer import BoardVisualizer
from .chess_engine import ChessEngine
from .pieces import Color, PieceSymbols


class ChessApp:
    """Основное окно игры в шахматы."""

    BG = '#2d3e50'
    PANEL_BG = '#3a4f65'
    TEXT = '#ffffff'
    ACCENT = '#f0c040'

    def __init__(self):
        self.engine = ChessEngine()
        self.engine.initialize()
        self.visualizer: Optional[BoardVisualizer] = None
        self.selected_square: Optional[int] = None
        self.legal_targets: Set[int] = set()

        self.root = tk.Tk()
        self._setup_window()
        self._setup_menu()
        self._create_ui_elements()
        self._bind_hotkeys()
        self.root.title("Игра в шахматы")
        self._refresh_ui()
        self.root.update_idletasks()
        self.root.minsize(self.root.winfo_reqwidth(), self.root.winfo_reqheight())

    # --- Окно и меню ---

    def _setup_window(self):
        """Подготовить главное окно."""
        self.main_container = tk.Frame(self.root, bg=self.BG)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            self.main_container,
            text="Игра в шахматы",
            font=('Arial', 16, 'bold'),
            bg=self.BG,
            fg=self.TEXT,
        ).pack(fill=tk.X, pady=(8, 0))

    def _setup_menu(self):
        """Создать меню и запомнить пункт отмены хода."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        self.game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Игра", menu=self.game_menu)
        self.game_menu.add_command(
            label="Начать новую игру",
            command=self._new_game,
            accelerator='Ctrl+N',
        )
        self.game_menu.add_separator()
        self.game_menu.add_command(
            label="Отменить ход",
            command=self._undo_move,
            accelerator='Ctrl+Z',
            state=tk.DISABLED,
        )
        self.undo_menu_index = self.game_menu.index("end")
        self.game_menu.add_separator()
        self.game_menu.add_command(
            label="Выход",
            command=self.root.destroy,
            accelerator='Alt+F4',
        )

        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Смотреть", menu=view_menu)
        view_menu.add_command(
            label="История ходов",
            command=self._show_history,
            accelerator='Ctrl+H',
        )

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(
            label="Информация об игре",
            command=self._show_info,
            accelerator='F1',
        )

    def _bind_hotkeys(self):
        """Привязать горячие клавиши, указанные в меню."""
        self.root.bind_all('<Control-n>', lambda event: self._new_game())
        self.root.bind_all('<Control-z>', lambda event: self._undo_move())
        self.root.bind_all('<Control-h>', lambda event: self._show_history())
        self.root.bind_all('<F1>', lambda event: self._show_info())

    # --- Панели ---

    def _create_ui_elements(self):
        """Создать панель хода, статуса и взятых фигур."""
        self.info_frame = tk.Frame(
            self.main_container,
            bg=self.BG,
            highlightthickness=1,
            highlightbackground='#4a6fa5',
        )
        self.info_frame.pack(fill=tk.X, pady=(10, 0))

        self.turn_label = tk.Label(
            self.info_frame,
            text="Ход белых",
            font=('Arial', 12, 'bold'),
            bg=self.BG,
            fg=self.TEXT,
        )
        self.turn_label.pack(side=tk.LEFT, padx=(10, 5))

        self.status_label = tk.Label(
            self.info_frame,
            text="",
            font=('Arial', 12, 'bold'),
            bg=self.BG,
            fg=self.ACCENT,
        )
        self.status_label.pack(side=tk.LEFT, padx=(5, 10))

        self.captured_pieces_frame = tk.Frame(self.main_container, bg=self.PANEL_BG)
        self.captured_pieces_frame.pack(fill=tk.X, pady=(8, 0))

        white_row = tk.Frame(self.captured_pieces_frame, bg=self.PANEL_BG)
        white_row.pack(fill=tk.X, padx=10, pady=(4, 2))
        self.white_captured_label = tk.Label(
            white_row,
            text="Белые взяли: 0 (0 очков)",
            font=('Arial', 11, 'bold'),
            bg=self.PANEL_BG,
            fg=self.TEXT,
            width=27,
            anchor='w',
        )
        self.white_captured_label.pack(side=tk.LEFT)
        self.white_captured_container = tk.Frame(
            white_row,
            bg='white',
            highlightthickness=1,
            highlightbackground='#b8c6d9',
        )
        self.white_captured_container.pack(side=tk.LEFT, padx=(5, 0))

        black_row = tk.Frame(self.captured_pieces_frame, bg=self.PANEL_BG)
        black_row.pack(fill=tk.X, padx=10, pady=(2, 4))
        self.black_captured_label = tk.Label(
            black_row,
            text="Чёрные взяли: 0 (0 очков)",
            font=('Arial', 11, 'bold'),
            bg=self.PANEL_BG,
            fg=self.TEXT,
            width=27,
            anchor='w',
        )
        self.black_captured_label.pack(side=tk.LEFT)
        self.black_captured_container = tk.Frame(
            black_row,
            bg=self.BG,
            highlightthickness=1,
            highlightbackground='#4a6fa5',
        )
        self.black_captured_container.pack(side=tk.LEFT, padx=(5, 0))

    # --- Обновление интерфейса ---

    def _refresh_ui(self):
        """Синхронизировать все элементы интерфейса с движком."""
        self._update_turn_label()
        self._update_status_label()
        self._update_captured_count()
        self._update_menu_state()
        self._draw_board()

    def _update_turn_label(self):
        """Обновить индикатор текущего хода."""
        if self.engine.is_game_over:
            text = "Игра окончена"
        elif self.engine.turn == chess.WHITE:
            text = "Ход белых"
        else:
            text = "Ход чёрных"
        self.turn_label.config(text=text)

    def _update_status_label(self):
        """Показать шах, мат, пат или ничью."""
        board = self.engine.board
        text = ""
        color = self.ACCENT
        if board is not None:
            if board.is_checkmate():
                text, color = "Мат", '#ff6b6b'
            elif board.is_stalemate():
                text, color = "Пат", '#c0c0c0'
            elif self.engine.is_game_over:
                text, color = "Ничья", '#c0c0c0'
            elif board.is_check():
                text, color = "Шах", '#ffb347'
        self.status_label.config(text=text, fg=color)

    def _update_captured_count(self):
        """Обновить списки и стоимость взятых фигур."""
        white_taken = [
            piece for piece in self.engine.captured_pieces
            if piece.color == chess.BLACK
        ]
        black_taken = [
            piece for piece in self.engine.captured_pieces
            if piece.color == chess.WHITE
        ]
        white_score = self.engine.captured_score(chess.WHITE)
        black_score = self.engine.captured_score(chess.BLACK)

        self.white_captured_label.config(
            text=(
                f"Белые взяли: {len(white_taken)} "
                f"({white_score} {self._points_word(white_score)})"
            )
        )
        self.black_captured_label.config(
            text=(
                f"Чёрные взяли: {len(black_taken)} "
                f"({black_score} {self._points_word(black_score)})"
            )
        )

        self._draw_captured_pieces(white_taken, black_taken)

    def _draw_captured_pieces(self, white_taken: List[chess.Piece],
                              black_taken: List[chess.Piece]):
        """Показать реально взятые фигуры в соответствующих строках."""
        for widget in self.white_captured_container.winfo_children():
            widget.destroy()
        for widget in self.black_captured_container.winfo_children():
            widget.destroy()

        for piece in white_taken:
            self._add_captured_piece(
                self.white_captured_container,
                piece,
                bg='white',
                fill='black',
                color=Color.BLACK,
            )
        for piece in black_taken:
            self._add_captured_piece(
                self.black_captured_container,
                piece,
                bg=self.BG,
                fill='white',
                color=Color.WHITE,
            )

    def _add_captured_piece(self, container: tk.Widget, piece: chess.Piece,
                            bg: str, fill: str, color: Color):
        """Добавить один символ взятой фигуры."""
        symbol = PieceSymbols.get_symbol(piece.piece_type, color)
        fig_canvas = tk.Canvas(
            container,
            width=34,
            height=34,
            bg=bg,
            highlightthickness=0,
        )
        fig_canvas.create_text(
            17, 17,
            text=symbol,
            font=('Arial', 16, 'bold'),
            fill=fill,
        )
        fig_canvas.pack(side=tk.LEFT, padx=1)

    def _update_menu_state(self):
        """Сделать «Отменить ход» активным только при наличии истории."""
        state = tk.NORMAL if self.engine.move_history else tk.DISABLED
        self.game_menu.entryconfig(self.undo_menu_index, state=state)

    @staticmethod
    def _points_word(points: int) -> str:
        """Согласовать слово «очко» с числом."""
        if points % 10 == 1 and points % 100 != 11:
            return 'очко'
        if points % 10 in (2, 3, 4) and points % 100 not in (12, 13, 14):
            return 'очка'
        return 'очков'

    def _draw_board(self):
        """Перерисовать доску и подсветить короля под шахом."""
        if self.visualizer is None:
            self.visualizer = BoardVisualizer(self.main_container)

        board = self.engine.board
        check_square = None
        if board is not None and board.is_check():
            check_square = board.king(board.turn)
        self.visualizer.set_check_square(check_square)
        self.visualizer.draw_board(self.engine.pieces_data())

    # --- Действия ---

    def _new_game(self):
        """Начать новую игру."""
        if not messagebox.askyesno(
            "Подтвердить",
            "Начать новую игру? Текущая партия будет сброшена.",
        ):
            return

        self.engine.initialize()
        self._clear_selection(redraw=False)
        if self.visualizer is not None:
            self.visualizer.clear_last_move()
        self._refresh_ui()

    def _undo_move(self):
        """Отменить ровно один полуход."""
        if not self.engine.undo_move():
            return

        self._clear_selection(redraw=False)
        if self.visualizer is not None:
            self.visualizer.clear_last_move()
        self._refresh_ui()

    def _show_history(self):
        """Показать историю ходов в отдельном окне."""
        history_window = tk.Toplevel(self.root)
        history_window.title("История ходов")
        history_window.resizable(False, False)
        history_window.minsize(260, 240)

        rows = self._history_rows()
        if not rows:
            text_widget = tk.Text(history_window, wrap=tk.WORD, font=('Courier', 10))
            text_widget.pack(expand=True, fill=tk.BOTH)
            text_widget.insert(tk.END, "Ходов пока нет")
            return

        list_widget = tk.Listbox(
            history_window,
            font=('Courier', 10),
            selectmode=tk.SINGLE,
            width=36,
            height=min(20, max(4, len(rows))),
        )
        for row in rows:
            list_widget.insert(tk.END, row)
        list_widget.pack(expand=True, fill=tk.BOTH)

    def _history_rows(self) -> List[str]:
        """История в SAN парами: «1. e4 e5»."""
        history = self.engine.move_history
        rows = []
        for index in range(0, len(history), 2):
            number = index // 2 + 1
            white_move = history[index]
            black_move = history[index + 1] if index + 1 < len(history) else ''
            rows.append(f"{number}. {white_move} {black_move}".rstrip())
        return rows

    def _show_info(self):
        """Показать справку по игре."""
        info_text = """
Игра в шахматы
================

Правила:
- Игроки ходят по очереди, первыми ходят белые.
- Цель — поставить короля соперника под мат.

Ходы фигур:
- Пешка: на одну клетку вперёд; с начальной позиции — на две.
- Конь: буквой «Г».
- Ладья: по горизонтали и вертикали.
- Слон: по диагонали.
- Ферзь: по горизонтали, вертикали и диагонали.
- Король: на одну клетку в любом направлении.

Особые ходы:
- Рокировка: король и ладья.
- Взятие на проходе.
- Превращение пешки: ферзь, ладья, слон или конь.

Управление:
- Клик по своей фигуре — выбор, по подсвеченной клетке — ход.
- Ctrl+Z — отменить ход, Ctrl+N — новая игра.
- Ctrl+H — история ходов, F1 — эта справка.
        """
        messagebox.showinfo("Информация об игре", info_text)

    # --- Клики и ходы ---

    def _on_board_click(self, event):
        """Обработать клик по доске."""
        fen_coord = self.visualizer.xy_to_square(event.x, event.y)
        if fen_coord is not None:
            self._handle_board_click(fen_coord)

    def _handle_board_click(self, fen_coord: int):
        """Выбрать фигуру или сделать ход по клику."""
        if self.engine.is_game_over:
            return

        board = self.engine.board
        piece = board.piece_at(fen_coord)

        # Клик по своей фигуре — выбрать или перевыбрать.
        if piece is not None and piece.color == board.turn:
            if self.selected_square == fen_coord:
                self._clear_selection()
            else:
                self._select_square(fen_coord)
            return

        # Клик по подсвеченной клетке — сделать ход.
        if self.selected_square is not None and fen_coord in self.legal_targets:
            self._make_move(self.selected_square, fen_coord)
            return

        # Клик мимо — снять выделение.
        if self.selected_square is not None:
            self._clear_selection()

    def _select_square(self, square: int):
        """Выбрать фигуру и подсветить её ходы."""
        self.selected_square = square
        self.legal_targets = self.engine.legal_targets(square)
        self.visualizer.set_selection(square, self.legal_targets)
        self._draw_board()

    def _clear_selection(self, redraw: bool = True):
        """Снять выделение с фигуры."""
        self.selected_square = None
        self.legal_targets = set()
        if self.visualizer is not None:
            self.visualizer.set_selection(None, ())
        if redraw:
            self._draw_board()

    def _make_move(self, from_sq: int, to_sq: int):
        """Сделать ход, при необходимости спросив фигуру превращения."""
        promotion = None
        if self.engine.is_promotion_move(from_sq, to_sq):
            promotion = self._ask_promotion()
            if promotion is None:
                return

        from_square = chess.SQUARES[from_sq]
        to_square = chess.SQUARES[to_sq]

        if self.engine.make_move(from_square, to_square, promotion):
            self.visualizer.set_last_move(from_sq, to_sq)
            self._clear_selection(redraw=False)
            self._refresh_ui()
            self._notify_game_over()
        else:
            self._clear_selection()

    def _ask_promotion(self) -> Optional[int]:
        """Спросить, в какую фигуру превратить пешку."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Превращение пешки")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.grab_set()

        result = {"piece": None}

        tk.Label(
            dialog,
            text="Выберите фигуру:",
            font=('Arial', 11),
        ).pack(padx=20, pady=(15, 10))

        buttons = tk.Frame(dialog)
        buttons.pack(padx=20, pady=(0, 15))

        choices = (
            ("Ферзь", chess.QUEEN, '♕'),
            ("Ладья", chess.ROOK, '♖'),
            ("Слон", chess.BISHOP, '♗'),
            ("Конь", chess.KNIGHT, '♘'),
        )

        def choose(piece_type: int):
            result["piece"] = piece_type
            dialog.destroy()

        for label, piece_type, symbol in choices:
            tk.Button(
                buttons,
                text=f"{symbol}\n{label}",
                font=('Segoe UI Symbol', 13),
                width=7,
                command=lambda p=piece_type: choose(p),
            ).pack(side=tk.LEFT, padx=4)

        dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
        self.root.wait_window(dialog)
        return result["piece"]

    def _notify_game_over(self):
        """Показать результат партии."""
        if not self.engine.is_game_over:
            return

        outcome = self.engine.board.outcome(claim_draw=True)
        if outcome is None:
            message = "Партия окончена."
        elif outcome.termination == chess.Termination.CHECKMATE:
            winner = "белые" if outcome.winner == chess.WHITE else "чёрные"
            message = f"Мат! Победили {winner}."
        elif outcome.termination == chess.Termination.STALEMATE:
            message = "Пат. Ничья."
        elif outcome.termination == chess.Termination.INSUFFICIENT_MATERIAL:
            message = "Ничья: недостаточно материала для мата."
        elif outcome.termination in (
            chess.Termination.FIFTY_MOVES,
            chess.Termination.SEVENTYFIVE_MOVES,
        ):
            message = "Ничья: правило 50 ходов."
        elif outcome.termination in (
            chess.Termination.THREEFOLD_REPETITION,
            chess.Termination.FIVEFOLD_REPETITION,
        ):
            message = "Ничья: троекратное повторение позиции."
        elif outcome.winner is None:
            message = "Ничья."
        else:
            winner = "белые" if outcome.winner == chess.WHITE else "чёрные"
            message = f"Партия окончена. Победили {winner}."

        messagebox.showinfo("Партия окончена", message)

    # --- Запуск ---

    def run(self) -> bool:
        """Запустить приложение и вернуть успешность завершения."""
        self.visualizer.canvas.bind('<Button-1>', self._on_board_click)
        result = self.root.mainloop()
        return result == 0 if isinstance(result, int) else True

    def destroy(self):
        """Закрыть приложение."""
        self.root.destroy()
