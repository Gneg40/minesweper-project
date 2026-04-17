"""
Модуль представления игры Сапёр.
Содержит классы для отображения игры в разных режимах.
"""

import pygame
from typing import Tuple
from model import MField, MCell
from controller import MGame


class MPGViewCell:
    """
    Отрисовщик отдельной ячейки в pygame режиме.

    Атрибуты:
        CELL_SIDE (int): Размер стороны ячейки в пикселях
        COLOR_BORDER (tuple): Цвет границы
        COLOR_CLOSED (tuple): Цвет закрытой ячейки
        COLOR_MINED (tuple): Цвет ячейки с миной
        COLOR_OPENED (tuple): Цвет открытой ячейки
        COLOR_QUESTIONED (tuple): Цвет ячейки с вопросом
        COLOR_FLAGGED (tuple): Цвет ячейки с флагом
    """

    CELL_SIDE = 40
    COLOR_BORDER = (0, 0, 0)
    COLOR_CLOSED = (80, 80, 80)
    COLOR_MINED = (200, 0, 0)
    COLOR_OPENED = (255, 255, 255)
    COLOR_QUESTIONED = (0, 0, 255)
    COLOR_FLAGGED = (0, 255, 0)
    BUTTON_COLOR = (100, 100, 100)
    BUTTON_HOVER_COLOR = (150, 150, 150)

    def __init__(self, screen: pygame.Surface):
        """
        Инициализация отрисовщика ячеек.

        Args:
            screen: Поверхность pygame для отрисовки
        """
        self.screen = screen
        self.cell_font = pygame.font.SysFont('Comic Sans MS', 20, True)

    def draw(self, cell: MCell, row: int, col: int, show_mines: bool, m_count: int, offset_y: int = 0):
        """
        Отрисовка ячейки.

        Args:
            cell: Ячейка для отрисовки
            row: Номер строки
            col: Номер столбца
            show_mines: Показывать ли мины
            m_count: Количество мин по соседству
            offset_y: Вертикальный сдвиг для всех элементов, кроме кнопок сложности
        """
        base_x = MPGViewCell.CELL_SIDE * (col + 1)
        base_y = MPGViewCell.CELL_SIDE * (row + 1) + 70 + offset_y

        color = self._get_bg_color(cell, show_mines)
        cell_rect = (base_x, base_y, MPGViewCell.CELL_SIDE, MPGViewCell.CELL_SIDE)
        pygame.draw.rect(self.screen, color, cell_rect, 0)
        pygame.draw.rect(self.screen, MPGViewCell.COLOR_BORDER, cell_rect, 2)

        if cell.is_opened:
            if m_count and not cell.is_mined:
                self._draw_mines_count(base_x, base_y, m_count)
        else:
            if cell.state == MCell.FLAGGED:
                self._draw_flag(base_x, base_y)
            elif cell.state == MCell.QUESTIONED:
                self._draw_question(base_x, base_y)

    def _get_bg_color(self, cell: MCell, show_mines: bool) -> Tuple[int, int, int]:
        """
        Получение цвета фона ячейки.

        Args:
            cell: Ячейка
            show_mines: Показывать ли мины

        Returns:
            tuple: Цвет в формате RGB
        """
        color = MPGViewCell.COLOR_OPENED if cell.is_opened else MPGViewCell.COLOR_CLOSED
        if show_mines and cell.is_mined:
            color = MPGViewCell.COLOR_MINED
        return color

    def _draw_question(self, base_x: int, base_y: int):
        """Отрисовка знака вопроса."""
        ts = self.cell_font.render('?', False, (255, 0, 0))
        text_rect = ts.get_rect()
        self.screen.blit(
            ts,
            (base_x + (MPGViewCell.CELL_SIDE - text_rect.width) // 2,
             base_y + (MPGViewCell.CELL_SIDE - text_rect.height) // 2)
        )

    def _draw_flag(self, base_x: int, base_y: int):
        """Отрисовка флага."""
        pygame.draw.line(
            self.screen,
            MPGViewCell.COLOR_FLAGGED,
            (base_x + MPGViewCell.CELL_SIDE // 2 + 5, base_y + 10),
            (base_x + MPGViewCell.CELL_SIDE // 2 + 5, base_y + MPGViewCell.CELL_SIDE - 10),
            2
        )
        pygame.draw.rect(
            self.screen,
            MPGViewCell.COLOR_FLAGGED,
            (base_x + MPGViewCell.CELL_SIDE // 2 - 5, base_y + 10, 10, 10),
            0
        )

    def _draw_mines_count(self, base_x: int, base_y: int, m_count: int):
        """
        Отрисовка количества мин по соседству.

        Args:
            base_x: Базовая координата X
            base_y: Базовая координата Y
            m_count: Количество мин
        """
        ts = self.cell_font.render(str(m_count), False, (0, 0, 150))
        text_rect = ts.get_rect()
        self.screen.blit(
            ts,
            (base_x + (MPGViewCell.CELL_SIDE - text_rect.width) // 2,
             base_y + (MPGViewCell.CELL_SIDE - text_rect.height) // 2)
        )


class MPGView:
    """
    Pygame представление игры.

    Атрибуты:
        game (MGame): Контроллер игры
        screen (pygame.Surface): Поверхность для отрисовки
        cell_drawer (MPGViewCell): Отрисовщик ячеек
        button_rect (pygame.Rect): Прямоугольник кнопки "Новая игра"
        difficulty_buttons (dict): Кнопки выбора сложности
        offset_y (int): Сдвиг всех элементов вниз, кроме кнопок сложности
    """

    def __init__(self, game: MGame):
        """
        Инициализация pygame представления.

        Args:
            game: Контроллер игры
        """
        self.game = game
        pygame.init()
        pygame.font.init()

        self.x = self.y = 0
        self.current_row = self.current_col = 0
        self.button_hovered = False
        self.offset_y = 60  # Сдвиг всех элементов вниз

        self.interface_font = pygame.font.SysFont('Comic Sans MS', 20, True)
        self.button_font = pygame.font.SysFont('Comic Sans MS', 30, True)

        # Используем актуальные размеры из game
        self.screen_width = (self.game.cols + 2) * MPGViewCell.CELL_SIDE
        self.screen_height = (self.game.rows + 6) * MPGViewCell.CELL_SIDE + self.offset_y

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Сапёр — Средняя")

        self.cell_drawer = MPGViewCell(self.screen)
        self._create_new_game_button()
        self.difficulty_buttons = self._create_difficulty_buttons()

    def _create_difficulty_buttons(self):
        """Создаёт компактные кнопки выбора сложности."""
        button_width = 90
        button_height = 35
        spacing = 8
        start_x = 10
        start_y = 10

        buttons = {}
        font = pygame.font.SysFont('Comic Sans MS', 16, True)
        for i, level in enumerate(MGame.DIFFICULTY_LEVELS.keys()):
            text = font.render(level, True, (255, 255, 255))
            width = max(button_width, text.get_width() + 10)
            rect = pygame.Rect(
                start_x + i * (width + spacing),
                start_y,
                width,
                button_height
            )
            buttons[level] = rect
        return buttons

    def _update_screen_size(self):
        """Обновляет размер экрана под текущее поле."""
        self.screen_width = (self.game.cols + 2) * MPGViewCell.CELL_SIDE
        self.screen_height = (self.game.rows + 6) * MPGViewCell.CELL_SIDE + self.offset_y
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        self._create_new_game_button()

    def _create_new_game_button(self):
        """Создание кнопки 'Новая игра' с учётом сдвига."""
        button_width = 200
        button_height = 50
        button_x = (self.screen_width - button_width) // 2
        button_y = (self.game.rows + 2) * MPGViewCell.CELL_SIDE + 90 + self.offset_y
        self.button_rect = pygame.Rect(button_x, button_y, button_width, button_height)

    def loop(self):
        """Главный цикл игры."""
        clock = pygame.time.Clock()
        running = True

        while running:
            running = self._process_events()
            self._draw_scene()
            clock.tick(60)

        pygame.quit()

    def _process_events(self) -> bool:
        """Обработка событий pygame."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            mouse_pos = pygame.mouse.get_pos()
            self.button_hovered = self.button_rect.collidepoint(mouse_pos)

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Клик по кнопкам сложности
                for level, rect in self.difficulty_buttons.items():
                    if rect.collidepoint(event.pos):
                        self.game.set_difficulty(level)
                        self._update_screen_size()
                        pygame.display.set_caption(f"Сапёр — {level}")
                        return True

                if self.button_rect.collidepoint(event.pos):
                    self.game.new_game()
                elif (0 <= self.current_row < self.game.rows and
                      0 <= self.current_col < self.game.cols):
                    if event.button == 1:
                        self.game.handle_left_click(self.current_row, self.current_col)
                    elif event.button == 3:
                        self.game.handle_right_click(self.current_row, self.current_col)

            elif event.type == pygame.MOUSEMOTION:
                self.x, self.y = event.pos
                # Обновляем координаты с учётом сдвига поля (+70) и offset_y
                self.current_row = (self.y - 70 - self.offset_y) // MPGViewCell.CELL_SIDE - 1
                self.current_col = self.x // MPGViewCell.CELL_SIDE - 1

        return True

    def _draw_scene(self):
        """Отрисовка всей сцены."""
        self.screen.fill((255, 255, 255))
        self._draw_difficulty_buttons()
        self._draw_stats()
        self._draw_game_result()
        self._draw_debug()
        self._draw_field(self.game.gameover and not self.game.gamewin)
        self._draw_new_game_button()
        pygame.display.flip()

    def _draw_difficulty_buttons(self):
        """Отрисовка адаптивных кнопок сложности — без сдвига."""
        font = pygame.font.SysFont('Comic Sans MS', 16, True)
        for level, rect in self.difficulty_buttons.items():
            is_current = (
                self.game.rows,
                self.game.cols,
                self.game.mines_initial
            ) == MGame.DIFFICULTY_LEVELS[level]

            color = (200, 200, 255) if is_current else (100, 100, 100)
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)

            text = font.render(level, True, (255, 255, 255))
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)

    def _draw_stats(self):
        """Отрисовка статистики — центр вверху, с учётом сдвига"""
        text = f'Флагов: {self.game.field.get_selected_mine_count()}/{self.game.mines_initial}'
        surface = self.interface_font.render(text, False, (0, 0, 0))
        x = (self.screen_width - surface.get_width()) // 2
        y = 10 + self.offset_y
        self.screen.blit(surface, (x, y))

    def _draw_game_result(self):
        """Отрисовка результата игры — чуть ниже статистики"""
        if not self.game.gameover:
            text = 'Игра продолжается'
        else:
            text = 'Вы выиграли!' if self.game.gamewin else 'Вы проиграли!'
        surface = self.interface_font.render(text, False, (0, 0, 0))
        x = (self.screen_width - surface.get_width()) // 2
        y = 40 + self.offset_y
        self.screen.blit(surface, (x, y))

    def _draw_debug(self):
        """Отрисовка отладочной информации — слева, над кнопкой"""
        text = f'({self.x}, {self.y}) | ({self.current_row}, {self.current_col})'
        surface = self.interface_font.render(text, False, (80, 80, 80))
        y = self.button_rect.top - 30
        self.screen.blit(surface, (10, y))

    def _draw_field(self, show_mines: bool = False):
        """Отрисовка игрового поля с учётом сдвига."""
        for i in range(self.game.rows):
            for j in range(self.game.cols):
                neighbors = self.game.field.get_neighbors_mine_count(i, j)
                self.cell_drawer.draw(
                    self.game.field.data[i][j],
                    i, j,
                    show_mines,
                    neighbors,
                    offset_y=self.offset_y
                )

    def _draw_new_game_button(self):
        """Отрисовка кнопки 'Новая игра'."""
        color = self.cell_drawer.BUTTON_HOVER_COLOR if self.button_hovered else self.cell_drawer.BUTTON_COLOR
        pygame.draw.rect(self.screen, color, self.button_rect)
        pygame.draw.rect(self.screen, (0, 0, 0), self.button_rect, 2)

        text = self.button_font.render('Новая игра', True, (255, 255, 255))
        text_rect = text.get_rect(center=self.button_rect.center)
        self.screen.blit(text, text_rect)


class MTextView:
    """
    Текстовое представление игры (консольный режим).
    """

    def __init__(self, game: MGame):
        self.game = game

    def _draw_cell(self, row: int, col: int, show_mines: bool):
        cell = self.game.field.data[row][col]
        if show_mines and cell.is_mined:
            state = 'M'
        else:
            if cell.is_opened:
                state = str(self.game.field.get_neighbors_mine_count(row, col))
                if state == '0':
                    state = '.'
            else:
                state = MCell.MARK_STATES[cell.state]
        print(state, end='')

    def _draw_field(self, show_mines: bool = False):
        print('  |', end=' ')
        for i in range(self.game.cols):
            print(i, end=' ')
        print()
        print('--' + '--' * self.game.cols)

        for i in range(self.game.rows):
            print(i, end=' | ')
            for j in range(self.game.cols):
                self._draw_cell(i, j, show_mines)
                print(end=' ')
            print()

    def _draw_stats(self):
        print(f'Установлено флагов: {self.game.field.get_selected_mine_count()}')

    def _get_prompt(self) -> str:
        return (f'Введите 3 числа (строка[0-{self.game.rows - 1}], '
                f'столбец[0-{self.game.cols - 1}], действие[0-открыть, 1-флаг/вопрос]): ')

    def _read_step_data(self) -> Tuple[int, int, int]:
        while True:
            try:
                prompt = self._get_prompt()
                row, col, action = map(int, input(prompt).split())

                if (0 <= row < self.game.rows and
                    0 <= col < self.game.cols and
                    action in [0, 1]):
                    return row, col, action
                else:
                    print("Неверные координаты или действие!")
            except ValueError:
                print("Ошибка ввода! Введите три числа через пробел.")

    def loop(self):
        while not self.game.gameover:
            self._step()

        self._draw_field(True)
        if self.game.gamewin:
            print('Вы выиграли!')
        else:
            print('Вы проиграли!')

    def _step(self):
        self._draw_field()
        self._draw_stats()
        row, col, action = self._read_step_data()
        print()

        if action == 0:
            self.game.handle_left_click(row, col)
        else:
            self.game.handle_right_click(row, col)
