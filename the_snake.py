"""Классическая змейка на Pygame: движение, яблоки и самоукус."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
START_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = frozenset(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
KEY_DIRECTIONS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый игровой объект с позицией и цветом."""

    def __init__(self):
        self.position = START_POSITION
        self.body_color = None

    def draw(self):
        """Определить отрисовку в дочернем классе."""
        pass

    def draw_cell(self, position):
        """Нарисовать одну ячейку цвета объекта с рамкой."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, которое появляется в свободной клетке поля."""

    def __init__(self, occupied_positions=()):
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Выбрать свободную клетку или None, если поле заполнено."""
        free_cells = ALL_CELLS.difference(occupied_positions)
        self.position = choice(tuple(free_cells)) if free_cells else None

    def draw(self):
        """Нарисовать яблоко, если на поле есть место для него."""
        if self.position is not None:
            self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка со списком сегментов и направлением движения."""

    def __init__(self):
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset(RIGHT)

    def update_direction(self):
        """Применить отложенный поворот и очистить его."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Сдвинуть змейку на клетку с переходом через границы."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def grow(self):
        """Увеличить длину, сохранив хвост текущего хода."""
        self.length += 1
        if self.last is not None:
            self.positions.append(self.last)
            self.last = None

    def draw(self):
        """Стереть покинутую клетку и нарисовать сегменты змейки."""
        if self.last is not None:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)
        for position in self.positions:
            self.draw_cell(position)

    def get_head_position(self):
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def reset(self, direction=None):
        """Вернуть змейку в центр, выбрав направление нового раунда."""
        self.position = START_POSITION
        self.length = 1
        self.positions = [self.position]
        self.direction = direction or choice(DIRECTIONS)
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обработать стрелки, закрытие окна и выход по Escape."""
    for event in pygame.event.get():
        if (event.type == pygame.QUIT
                or event.type == pygame.KEYDOWN
                and event.key == pygame.K_ESCAPE):
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            game_object.next_direction = KEY_DIRECTIONS.get(
                (event.key, game_object.direction),
                game_object.next_direction,
            )


def main():
    """Запустить игру и обновлять состояние поля до выхода."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    best_length = snake.length
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.grow()
            best_length = max(best_length, snake.length)
            apple.randomize_position(snake.positions)

        if (snake.get_head_position() in snake.positions[1:]
                or apple.position is None):
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        pygame.display.set_caption(f'Змейка | Рекорд: {best_length}')
        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
