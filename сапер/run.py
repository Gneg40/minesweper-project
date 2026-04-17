"""
Главный модуль запуска игры Сапёр.

Поддерживает два режима:
    --text : консольный режим
    --pg   : графический режим с pygame

Примеры запуска:
    python run.py --text
    python run.py --pg
"""

import sys
from model import MField
from controller import MGame
from view import MTextView, MPGView


def main():
    """
    Основная функция запуска игры.
    """
    if len(sys.argv) != 2:
        print(__doc__)
        return

    # Начинаем со среднего уровня (классика)
    rows, cols, mines = 16, 16, 40
    field = MField(rows=rows, cols=cols, mines_count=mines)
    game = MGame(field)

    if sys.argv[1] == '--text':
        view = MTextView(game)
    elif sys.argv[1] == '--pg':
        view = MPGView(game)
    else:
        print(__doc__)
        return

    view.loop()


if __name__ == '__main__':
    main()
