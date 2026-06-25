import random


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        rows = random.randint(1, 6)
        cols = random.randint(1, 6)
        image = [[random.randint(0, 5) for _ in range(cols)] for _ in range(rows)]
        sr = random.randint(0, rows - 1)
        sc = random.randint(0, cols - 1)
        color = random.randint(0, 10)
        tests.append((image, sr, sc, color))
    tests.append(([[1,1,1],[1,1,0],[1,0,1]], 1, 1, 2))
    tests.append(([[0,0,0],[0,0,0]], 0, 0, 0))
    return tests
