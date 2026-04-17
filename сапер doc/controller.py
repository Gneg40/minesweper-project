"""
Модуль контроллера игры Сапёр.
Обрабатывает пользовательский ввод и взаимодействует с моделью.
"""

from typing import Optional
from model import MField, MCell


class MGame:
    """
    Контроллер игры Сапёр.
    
    Управляет игровой логикой, обрабатывает клики пользователя
    и проверяет условия окончания игры.
    
    .. attribute:: field
        :type: MField
        Модель игрового поля.
    
    .. attribute:: rows
        :type: int
        Количество строк.
    
    .. attribute:: cols
        :type: int
        Количество столбцов.
    
    .. attribute:: mines_initial
        :type: int
        Начальное количество мин.
    
    .. attribute:: mines_left
        :type: int
        Оставшееся количество мин (неразмеченных флагами).
    
    .. attribute:: gameover
        :type: bool
        Флаг окончания игры.
    
    .. attribute:: gamewin
        :type: bool
        Флаг победы.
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
        
        :param field: Модель игрового поля
        :type field: MField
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
        
        Циклически переключает состояние ячейки:
        закрыто -> флаг -> вопрос -> закрыто.
        Обновляет счетчик оставшихся мин при установке/снятии флага.
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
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
        
        Открывает ячейку и, если это необходимо, рекурсивно открывает
        соседние ячейки. При попадании на мину игра завершается поражением.
        
        :param row: Номер строки
        :type row: int
        :param col: Номер столбца
        :type col: int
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
        """
        Проверка условия окончания игры.
        
        Игра считается выигранной, если все закрытые ячейки являются минами
        (то есть количество закрытых ячеек равно количеству оставшихся мин).
        """
        closed_cells = self.field.get_closed_cells_count()
        if closed_cells == 0 and self.mines_left == 0:
            self.gameover = True
            self.gamewin = True

    def new_game(self):
        """
        Начало новой игры.
        
        Сбрасывает поле и все игровые параметры.
        """
        self.field.reset()
        self.mines_left = self.field.mines_count
        self.gameover = False
        self.gamewin = False

    def set_difficulty(self, level_name: str):
        """
        Установка сложности и пересоздание поля.
        
        :param level_name: Название уровня из DIFFICULTY_LEVELS
        :type level_name: str
        :raises ValueError: Если указан неизвестный уровень сложности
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