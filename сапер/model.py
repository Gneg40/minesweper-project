"""
Модуль модели игры Сапёр.
Содержит классы для представления ячейки и игрового поля.
"""

import random
from typing import Optional, List, Tuple

class MCell:
    """
    Класс, представляющий одну ячейку игрового поля.
    
    Атрибуты:
        CLOSED (int): Константа для закрытого состояния ячейки
        FLAGGED (int): Константа для состояния с флагом
        QUESTIONED (int): Константа для состояния с вопросом
        MARK_STATES (list): Список возможных состояний ячейки
    """
    
    CLOSED = 0
    FLAGGED = 1
    QUESTIONED = 2
    MARK_STATES = ['X', '!', '?']

    def __init__(self, is_opened: bool = False, is_mined: bool = False, state: Optional[int] = None):
        """
        Инициализация ячейки.
        
        Args:
            is_opened: Открыта ли ячейка
            is_mined: Содержит ли ячейка мину
            state: Состояние ячейки (закрыта, флаг, вопрос)
        """
        self.state = state if state is not None else MCell.CLOSED
        self.is_mined = is_mined
        self.is_opened = is_opened

    def next_state(self) -> int:
        """
        Переключение на следующее состояние ячейки.
        
        Returns:
            int: Новое состояние ячейки
        """
        self.state = (self.state + 1) % len(MCell.MARK_STATES)
        return self.state

    def open(self) -> int:
        """
        Открытие ячейки.
        
        Returns:
            int: 1 если ячейка содержит мину, -1 если помечена флагом, иначе 0
        """
        if self.state != MCell.FLAGGED:
            self.is_opened = True
            return int(self.is_mined)
        return -1


class MField:
    """
    Модель игрового поля Сапёр.
    
    Атрибуты:
        rows (int): Количество строк
        cols (int): Количество столбцов
        mines_count (int): Количество мин на поле
        data (list): Двумерный массив ячеек
    """

    def __init__(self, rows: int, cols: int, mines_count: int):
        """
        Инициализация игрового поля.
        
        Args:
            rows: Количество строк
            cols: Количество столбцов
            mines_count: Количество мин
        """
        self.rows = rows
        self.cols = cols
        self.mines_count = mines_count
        self.data = self._create_field(cols, rows)
        self._set_mines(mines_count)

    def _create_field(self, cols: int, rows: int) -> List[List[MCell]]:
        """
        Создание пустого поля.
        
        Args:
            cols: Количество столбцов
            rows: Количество строк
            
        Returns:
            list: Двумерный массив ячеек
        """
        return [[MCell() for _ in range(cols)] for _ in range(rows)]

    def get_cell_or_none(self, row: int, col: int) -> Optional[MCell]:
        """
        Получение ячейки по координатам.
        
        Args:
            row: Номер строки
            col: Номер столбца
            
        Returns:
            Optional[MCell]: Ячейка или None, если координаты вне поля
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.data[row][col]
        return None

    def _get_random_cell(self) -> MCell:
        """
        Получение случайной ячейки.
        
        Returns:
            MCell: Случайная ячейка
        """
        row = random.randint(0, self.rows - 1)
        col = random.randint(0, self.cols - 1)
        return self.get_cell_or_none(row, col)

    def _set_mines(self, count: int):
        """
        Установка мин на поле.
        
        Args:
            count: Количество мин для установки
        """
        for _ in range(count):
            cell = self._get_random_cell()
            while cell.is_mined:
                cell = self._get_random_cell()
            cell.is_mined = True

    def get_neighbors_mine_count(self, row: int, col: int) -> int:
        """
        Подсчет количества мин вокруг ячейки.
        
        Args:
            row: Номер строки
            col: Номер столбца
            
        Returns:
            int: Количество мин по соседству
        """
        result = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                cell = self.get_cell_or_none(row + i, col + j)
                if cell and cell.is_mined:
                    result += 1
        return result

    def update_cell_state(self, row: int, col: int) -> int:
        """
        Изменение состояния ячейки (флаг/вопрос/закрыто).
        
        Args:
            row: Номер строки
            col: Номер столбца
            
        Returns:
            int: Новое состояние ячейки
        """
        return self.data[row][col].next_state()

    def open_cell(self, row: int, col: int) -> int:
        """
        Открытие ячейки.
        
        Args:
            row: Номер строки
            col: Номер столбца
            
        Returns:
            int: Результат открытия
        """
        return self.data[row][col].open()

    def get_selected_mine_count(self) -> int:
        """
        Подсчет количества установленных флагов.
        
        Returns:
            int: Количество флагов
        """
        return sum(1 for row in self.data for cell in row if cell.state == MCell.FLAGGED)

    def get_closed_cells_count(self) -> int:
        """
        Подсчет количества закрытых ячеек.
        
        Returns:
            int: Количество закрытых ячеек
        """
        return sum(1 for row in self.data for cell in row 
                  if cell.state == MCell.CLOSED and not cell.is_opened)

    def open_near_cells(self, row: int, col: int):
        """
        Рекурсивное открытие соседних ячеек.
        
        Args:
            row: Номер строки
            col: Номер столбца
        """
        cell = self.get_cell_or_none(row, col)
        if not cell or cell.is_opened or cell.state == MCell.FLAGGED:
            return
        
        cell.open()
        
        if self.get_neighbors_mine_count(row, col) == 0:
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if i == 0 and j == 0:
                        continue
                    self.open_near_cells(row + i, col + j)
    
    def reset(self):
        """Сброс поля для новой игры."""
        self.data = self._create_field(self.cols, self.rows)
        self._set_mines(self.mines_count)