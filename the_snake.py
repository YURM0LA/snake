
from random import choice

import pygame

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

SPEED = 20

screen = None
clock = None

CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

ALL_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}

TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, body_color=(255, 255, 255)):
        """Инициализирует базовые атрибуты объекта."""
        self.position = CENTER
        self.body_color = body_color

    def draw(self):
        """Определяет метод отрисовки игрового объекта."""
        pass

    def draw_cell(self, position, color):
        """Отрисовывает одну ячейку игрового поля."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

class Apple(GameObject):
    """Класс, описывающий яблоко."""

    def __init__(self):
        """Создаёт яблоко и устанавливает его начальную позицию."""
        super().__init__(APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self, snake_positions=None):
        """Выбирает свободную ячейку для размещения яблока."""
        occupied = set(snake_positions or [])
        free_cells = ALL_CELLS - occupied

        if free_cells:
            self.position = choice(tuple(free_cells))

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        self.draw_cell(self.position, self.body_color)

class Snake(GameObject):
    """Класс, описывающий змейку."""

    def __init__(self):
        """Создаёт змейку и устанавливает начальное состояние."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [CENTER]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, new_direction):
        """Обновляет направление движения змейки."""
        if new_direction != self.direction:
            self.direction = new_direction

    def move(self):
        """Перемещает змейку на одну ячейку."""
        head = self.get_head_position()
        dx, dy = self.direction

        new_head = (
            (head[0] + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head[1] + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовывает змейку и стирает последний сегмент."""
        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR)

        for position in self.positions[:-1]:
            self.draw_cell(position, self.body_color)

        self.draw_cell(
            self.get_head_position(),
            self.body_color
        )

def handle_keys(game_object):
    """Обрабатывает нажатия клавиш управления."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit

            new_direction = TURNS.get(
                (event.key, game_object.direction)
            )

            if new_direction:
                game_object.update_direction(new_direction)

def main():
    """Запускает основной игровой цикл."""
    global screen, clock

    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    pygame.display.set_caption('Змейка')

    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple()

    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.move()

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)
            continue

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        apple.draw()
        snake.draw()

        pygame.display.update()

if __name__ == '__main__':
    main()