"""
Модуль модели игры Сапёр.
Содержит классы для представления ячейки и игрового поля.
"""

import random
from typing import Optional, List, Tuple


class MCell:
    """
    Класс, представляющий одну ячейку игрового поля.
    
    .. attribute:: CLOSED
        :type: int
        :value: 0
        Константа для закрытого состояния ячейки.
    
    .. attribute:: FLAGGED
        :type: int
        :value: 1
        Константа для состояния с флагом.
    
    .. attribute:: QUESTIONED
        :type: int
        :value: 2
        Константа для состояния с вопросом.
    
    .. attribute:: MARK_STATES
        :type: list
        Список символьных представлений возможных состояний ячейки.
    
    .. attribute:: state
        :type: int
        Текущее состояние ячейки (CLOSED, FLAGGED или QUESTIONED).
    
    .. attribute:: is_mined
        :type: bool
        Содержит ли ячейка мину.
    
    .. attribute:: is_opened
        :type: bool
        Открыта ли ячейка.
    """
    
    CLOSED = 0
    FLAGGED = 1
    QUESTIONED = 2
    MARK_STATES = ['X', '!', '?']

    def __init__(self, is_opened: bool = False, is_mined: bool = False, state: Optional[int] = None):
        """
        Инициализация ячейки.
        
        :param is_opened: Открыта ли ячейка
        :type is_opened: bool
        :param is_mined: Содержит ли ячейка мину
        :type is_mined: bool
        :param state: Состояние ячейки (закрыта, флаг, вопрос)
        :type state: int, optional
        """
        self.state = state if state is not None else MCell.CLOSED
        self.is_mined = is_mined
        self.is_opened = is_opened

    def next_state(self) -> int:
        """
        Переключение на следующее состояние ячейки.
        
        Состояния циклически переключаются в порядке:
        CLOSED -> FLAGGED -> QUESTIONED -> CLOSED
        
        :return: Новое состояние ячейки
        :rtype: int
        """
        self.state = (self.state + 1) % len(MCell.MARK_STATES)
        return self.state

    def open(self) -> int:
        """
        Открытие ячейки.
        
        Ячейка открывается только если она не помечена флагом.
        
        :return:
            - 1 если ячейка содержит мину
            - -1 если ячейка помечена флагом
            - 0 в остальных случаях
        :rtype: int
        """
        if self.state != MCell.FLAGGED:
            self.is_opened = True
            return int(self.is_mined)
        return -1


class MField:
    """
    Модель игрового поля Сапёр.
    
    .. attribute:: rows
        :type: int
        Количество строк на поле.
    
    .. attribute:: cols
        :type: int
        Количество столбцов на поле.
    
    .. attribute:: mines_count
        :type: int
        Количество мин на поле.
    
    .. attribute:: data
        :type: list[list[MCell]]
        Двумерный массив ячеек поля.
    """

    def __init__(self, rows: int, cols: int, mines_count: int):
        """
        Инициализация игрового поля.
        
        :param rows: Количество строк
        :type rows: int
        :param cols: Количество столбцов
        :type cols: int
        :param mines_count: Количество мин
        :type mines_count: int
        """
        self.rows = rows
        self.cols = cols
        self.mines_count = mines_count
        self.data = self._create_field(cols, rows)
        self._set_mines(mines_count)

    def _create_field(self, cols: int, rows: int) -> List[List[MCell]]:
        """
        Создание пустого поля с закрытыми ячейками.
        
        :param cols: Количество столбцов
        :type cols: int
        :param rows: Количество строк
        :type rows: int
        :return: Двумерный массив ячеек
        :rtype: list[list[MCell]]
        """
        return [[MCell() for _ in range(cols)] for _ in range(rows)]

    def get_cell_or_none(self, row: int, col: int) -> Optional[MCell]:
        """
        Получение ячейки по координатам.
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
        :return: Ячейка или None, если координаты вне поля
        :rtype: MCell or None
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.data[row][col]
        return None

    def _get_random_cell(self) -> MCell:
        """
        Получение случайной ячейки поля.
        
        :return: Случайная ячейка
        :rtype: MCell
        """
        row = random.randint(0, self.rows - 1)
        col = random.randint(0, self.cols - 1)
        return self.get_cell_or_none(row, col)

    def _set_mines(self, count: int):
        """
        Установка мин на поле.
        
        Мины размещаются случайным образом, гарантируется отсутствие
        повторной установки мины в одну ячейку.
        
        :param count: Количество мин для установки
        :type count: int
        """
        for _ in range(count):
            cell = self._get_random_cell()
            while cell.is_mined:
                cell = self._get_random_cell()
            cell.is_mined = True

    def get_neighbors_mine_count(self, row: int, col: int) -> int:
        """
        Подсчет количества мин вокруг ячейки.
        
        Учитываются все 8 соседних ячеек (по горизонтали, вертикали и диагонали).
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
        :return: Количество мин по соседству
        :rtype: int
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
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
        :return: Новое состояние ячейки
        :rtype: int
        """
        return self.data[row][col].next_state()

    def open_cell(self, row: int, col: int) -> int:
        """
        Открытие ячейки.
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
        :return: Результат открытия (1 - мина, -1 - флаг, 0 - успешно)
        :rtype: int
        """
        return self.data[row][col].open()

    def get_selected_mine_count(self) -> int:
        """
        Подсчет количества установленных флагов.
        
        :return: Количество флагов на поле
        :rtype: int
        """
        return sum(1 for row in self.data for cell in row if cell.state == MCell.FLAGGED)

    def get_closed_cells_count(self) -> int:
        """
        Подсчет количества закрытых ячеек.
        
        :return: Количество закрытых ячеек
        :rtype: int
        """
        return sum(1 for row in self.data for cell in row 
                  if cell.state == MCell.CLOSED and not cell.is_opened)

    def open_near_cells(self, row: int, col: int):
        """
        Рекурсивное открытие соседних ячеек.
        
        Если открытая ячейка не имеет соседних мин, все соседние ячейки
        открываются автоматически. Процесс повторяется рекурсивно.
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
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
        """
        Сброс поля для новой игры.
        
        Поле очищается и мины размещаются заново.
        """
        self.data = self._create_field(self.cols, self.rows)
        self._set_mines(self.mines_count)