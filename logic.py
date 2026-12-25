"""Pure game rules for the Zip puzzle. No Pygame code belongs in this file."""

def is_adjacent(a, b):
    """Return True when two cells share an edge (not a diagonal)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def can_move(path, cell, level):
    """
    Check whether a cell can be added to the path.

    The first cell must be number 1. Later cells must be adjacent,
    unused, and any numbered cell must be the next number in sequence.
    """
    if not path:
        return cell == level["numbers"][1]

    if cell == path[-1]:
        return False

    if not is_adjacent(path[-1], cell):
        return False

    if cell in path:
        return False

    number_at_cell = None
    for number, position in level["numbers"].items():
        if position == cell:
            number_at_cell = number
            break

    visited_numbers = sum(
        1 for visited_cell in path
        if visited_cell in level["numbers"].values()
    )
    next_number = visited_numbers + 1

    if number_at_cell is not None and number_at_cell != next_number:
        return False

    return True


def is_solved(path, level):
    """Check that the path visits every cell once and all clues in order."""
    size = level["size"]
    total_cells = size * size

    if len(path) != total_cells:
        return False

    if len(set(path)) != total_cells:
        return False

    if path[0] != level["numbers"][1]:
        return False

    last_number = max(level["numbers"])
    if path[-1] != level["numbers"][last_number]:
        return False

    for index in range(1, len(path)):
        if not is_adjacent(path[index - 1], path[index]):
            return False

    numbered_positions = list(level["numbers"].values())
    encountered = [cell for cell in path if cell in numbered_positions]
    expected = [
        level["numbers"][number]
        for number in range(1, last_number + 1)
    ]
    return encountered == expected


# At least three assert tests for each required function.
if __name__ == "__main__":
    small_level = {"size": 2, "numbers": {1: (0, 0), 2: (1, 0)}}

    # is_adjacent tests
    assert is_adjacent((0, 0), (0, 1))
    assert is_adjacent((0, 0), (1, 0))
    assert not is_adjacent((0, 0), (1, 1))

    # can_move tests
    assert can_move([(0, 0)], (0, 1), small_level)
    assert not can_move([(0, 0)], (1, 1), small_level)
    assert not can_move([(0, 0), (0, 1)], (0, 0), small_level)

    # is_solved tests
    valid_path = [(0, 0), (0, 1), (1, 1), (1, 0)]
    valid_level = {"size": 2, "numbers": {1: (0, 0), 2: (1, 0)}}
    assert is_solved(valid_path, valid_level)
    assert not is_solved([(0, 0), (0, 1)], valid_level)
    assert not is_solved([(0, 0), (0, 1), (1, 0), (1, 1)], valid_level)

    print("All logic tests passed!")
