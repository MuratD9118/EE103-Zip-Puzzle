import sys
import random
import pygame
from logic import can_move, is_solved


def make_hamiltonian_path(size, seed):
    """
    Create a complete path through every cell exactly once.
    Randomized depth-first search makes the hidden solution less regular.
    """
    rng = random.Random(seed)
    start = (0, 0)
    path = [start]
    used = {start}

    def neighbours(cell):
        row, col = cell
        options = [
            (row - 1, col), (row + 1, col),
            (row, col - 1), (row, col + 1)
        ]
        return [
            cell_pos for cell_pos in options
            if 0 <= cell_pos[0] < size
            and 0 <= cell_pos[1] < size
            and cell_pos not in used
        ]

    def search(cell):
        if len(path) == size * size:
            return True

        options = neighbours(cell)
        rng.shuffle(options)

        # Prefer cells with fewer onward choices to reduce dead ends.
        options.sort(key=lambda pos: sum(
            1 for nxt in (
                (pos[0] - 1, pos[1]), (pos[0] + 1, pos[1]),
                (pos[0], pos[1] - 1), (pos[0], pos[1] + 1)
            )
            if 0 <= nxt[0] < size and 0 <= nxt[1] < size and nxt not in used
        ))

        for next_cell in options:
            used.add(next_cell)
            path.append(next_cell)
            if search(next_cell):
                return True
            path.pop()
            used.remove(next_cell)

        return False

    if not search(start):
        raise RuntimeError("Could not generate a puzzle path. Try another seed.")
    return path


def make_level(size, clue_count, seed):
    """Place ordered number clues along a hidden complete solution path."""
    solution = make_hamiltonian_path(size, seed)
    numbers = {}
    for number in range(1, clue_count + 1):
        index = round((number - 1) * (len(solution) - 1) / (clue_count - 1))
        numbers[number] = solution[index]
    return {"size": size, "numbers": numbers}


# Bigger grids and relatively sparse clues make later levels more challenging.
LEVEL_SETTINGS = [
    (3, 3), (4, 3), (4, 4), (5, 4), (5, 5),
    (6, 5), (6, 6), (7, 6), (7, 7), (7, 7)
]
LEVELS = [
    make_level(size, clues, seed=2027 + index * 37)
    for index, (size, clues) in enumerate(LEVEL_SETTINGS)
]

pygame.init()
WIDTH, HEIGHT = 760, 760
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Zip Puzzle - Challenge Edition")
clock = pygame.time.Clock()

BG = (18, 23, 34)
PANEL = (29, 37, 53)
CELL = (42, 53, 72)
GRID = (91, 109, 137)
WHITE = (242, 246, 252)
BLUE = (70, 174, 255)
GREEN = (77, 220, 151)
YELLOW = (255, 205, 91)
MUTED = (166, 180, 202)

font = pygame.font.SysFont("arial", 30, bold=True)
small_font = pygame.font.SysFont("arial", 20)
big_font = pygame.font.SysFont("arial", 48, bold=True)

level_index = 0
path = []
solved_message = False
dragging = False


def current_level():
    return LEVELS[level_index]


def reset_level():
    global path, solved_message, dragging
    path = [current_level()["numbers"][1]]
    solved_message = False
    dragging = False


def cell_rect(row, col, size):
    # Keep the board inside the available window, including on shorter screens.
    board_width = min(630, WIDTH - 90, HEIGHT - 260)
    board_width = max(210, board_width)
    cell_size = board_width // size
    board_left = (WIDTH - cell_size * size) // 2
    board_top = 165 + (board_width - cell_size * size) // 2
    return pygame.Rect(
        board_left + col * cell_size,
        board_top + row * cell_size,
        max(1, cell_size - 3),
        max(1, cell_size - 3)
    )


def mouse_cell(position):
    size = current_level()["size"]
    for row in range(size):
        for col in range(size):
            if cell_rect(row, col, size).collidepoint(position):
                return (row, col)
    return None


def try_cell(cell):
    global solved_message
    if solved_message or cell is None:
        return

    # Stepping back to the immediately previous cell undoes one move.
    if len(path) >= 2 and cell == path[-2]:
        path.pop()
        return

    if can_move(path, cell, current_level()):
        path.append(cell)
        if is_solved(path, current_level()):
            solved_message = True


def draw():
    screen.fill(BG)
    level = current_level()
    size = level["size"]

    pygame.draw.rect(screen, PANEL, (24, 20, WIDTH - 48, 125), border_radius=18)
    title = big_font.render("ZIP PUZZLE", True, WHITE)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 55)))

    level_text = font.render(
        f"LEVEL {level_index + 1} / {len(LEVELS)}", True, YELLOW
    )
    screen.blit(level_text, level_text.get_rect(center=(WIDTH // 2, 105)))

    subtitle = small_font.render(
        f"{size} x {size} grid     |     {len(level['numbers'])} number clues",
        True, MUTED
    )
    screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 155)))

    # Board cells
    for row in range(size):
        for col in range(size):
            rect = cell_rect(row, col, size)
            pygame.draw.rect(screen, CELL, rect, border_radius=7)
            pygame.draw.rect(screen, GRID, rect, 2, border_radius=7)

    # Player path
    centers = [cell_rect(row, col, size).center for row, col in path]
    if len(centers) > 1:
        pygame.draw.lines(
            screen, BLUE, False, centers, max(5, 11 - size)
        )

    # Number clues are drawn above the path.
    for number, (row, col) in level["numbers"].items():
        center = cell_rect(row, col, size).center
        radius = max(15, min(25, 34 - size * 2))
        pygame.draw.circle(screen, YELLOW, center, radius)
        number_text = font.render(str(number), True, BG)
        screen.blit(number_text, number_text.get_rect(center=center))

    footer_y = HEIGHT - 68
    pygame.draw.rect(screen, PANEL, (24, footer_y, WIDTH - 48, 52), border_radius=14)
    if solved_message:
        message = font.render("SOLVED!  Press SPACE for next level", True, GREEN)
    else:
        message = small_font.render(
            "Drag or click adjacent cells  |  R = restart",
            True, WHITE
        )
    screen.blit(message, message.get_rect(center=(WIDTH // 2, footer_y + 26)))

    pygame.display.flip()


reset_level()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = max(520, event.w), max(600, event.h)
            screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                reset_level()
            elif event.key == pygame.K_SPACE and solved_message:
                level_index = (level_index + 1) % len(LEVELS)
                reset_level()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            dragging = True
            try_cell(mouse_cell(event.pos))

        elif event.type == pygame.MOUSEMOTION and dragging:
            try_cell(mouse_cell(event.pos))

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragging = False

    draw()
    clock.tick(60)

pygame.quit()
sys.exit()
