"""
Модуль контроллера игры Сапёр.
Обрабатывает пользовательский ввод и взаимодействует с моделью.
"""

from typing import Optional
from model import MField, MCell


class MGame:
    """
    Контроллер игры Сапёр.

    Атрибуты:
        field (MField): Модель игрового поля
        rows (int): Количество строк
        cols (int): Количество столбцов
        mines_initial (int): Начальное количество мин
        mines_left (int): Оставшееся количество мин
        gameover (bool): Флаг окончания игры
        gamewin (bool): Флаг победы
    """

    # Классические уровни сложности: (rows, cols, mines_count)
    DIFFICULTY_LEVELS = {
        'Легкая': (9, 9, 10),
        'Средняя': (16, 16, 40),
        'Сложная': (16, 30, 99),
    }

    def __init__(self, field: MField):
        """
        Инициализация контроллера.

        Args:
            field: Модель игрового поля
        """
        self.field = field
        self.rows = self.field.rows
        self.cols = self.field.cols
        self.mines_initial = self.field.mines_count
        self.mines_left = self.field.mines_count
        self.gameover = False
        self.gamewin = False

    def handle_right_click(self, row: int, col: int):
        """
        Обработка правого клика (установка флага/вопроса).

        Args:
            row: Номер строки
            col: Номер столбца
        """
        if self.gameover:
            return

        result = self.field.update_cell_state(row, col)
        cell = self.field.get_cell_or_none(row, col)

        if result == MCell.FLAGGED and cell.is_mined:
            self.mines_left -= 1
        elif result == MCell.QUESTIONED and cell.is_mined:
            self.mines_left += 1

        self._check_gameover()

    def handle_left_click(self, row: int, col: int):
        """
        Обработка левого клика (открытие ячейки).

        Args:
            row: Номер строки
            col: Номер столбца
        """
        if self.gameover:
            return
        self.field.open_near_cells(row, col)
        result = self.field.open_cell(row, col)

        if result == 1:  # Попали на мину
            self.gameover = True
            self.gamewin = False

        self._check_gameover()

    def _check_gameover(self):
        """Проверка условия окончания игры."""
        closed_cells = self.field.get_closed_cells_count()
        if closed_cells == 0 and self.mines_left == 0:
            self.gameover = True
            self.gamewin = True

    def new_game(self):
        """Начало новой игры."""
        self.field.reset()
        self.mines_left = self.field.mines_count
        self.gameover = False
        self.gamewin = False

    def set_difficulty(self, level_name: str):
        """
        Установка сложности и пересоздание поля.

        Args:
            level_name: Название уровня из DIFFICULTY_LEVELS
        """
        if level_name not in self.DIFFICULTY_LEVELS:
            raise ValueError(f"Unknown difficulty: {level_name}")

        rows, cols, mines = self.DIFFICULTY_LEVELS[level_name]
        self.field = MField(rows=rows, cols=cols, mines_count=mines)
        self.rows = rows
        self.cols = cols
        self.mines_initial = mines
        self.mines_left = mines
        self.gameover = False
        self.gamewin = False
