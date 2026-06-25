import random


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        rows = random.randint(1, 8)
        cols = random.randint(1, 8)
        grid = [
            [random.choice(['0', '0', '1']) for _ in range(cols)]
            for _ in range(rows)
        ]
        tests.append((grid,))
    tests.append(([["1","1","1","1","0"],["1","1","0","1","0"],["1","1","0","0","0"],["0","0","0","0","0"]],))
    tests.append(([["1","1","0","0","0"],["1","1","0","0","0"],["0","0","1","0","0"],["0","0","0","1","1"]],))
    tests.append(([["0"]],))
    tests.append(([["1"]],))
    return tests
