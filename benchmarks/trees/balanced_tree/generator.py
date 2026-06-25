import random


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    # Balanced trees
    for _ in range(num_tests // 2):
        depth = random.randint(0, 5)
        vals = list(range(1, 2**depth))
        tests.append((vals,))
    # Random (possibly unbalanced)
    for _ in range(num_tests // 2):
        n = random.randint(0, 20)
        vals = []
        for i in range(n):
            vals.append(random.choice([random.randint(1, 100), None]))
        tests.append((vals,))
    tests.append(([3, 9, 20, None, None, 15, 7],))
    tests.append(([1, 2, 2, 3, 3, None, None, 4, 4],))
    tests.append(([],))
    return tests
