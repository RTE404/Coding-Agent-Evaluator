import random


def _random_tree(n: int) -> list:
    if n == 0:
        return []
    vals = [random.randint(1, 100)]
    for _ in range(n - 1):
        vals.append(random.choice([random.randint(1, 100), None]))
    return vals


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(0, 30)
        tests.append((_random_tree(n),))
    tests.append(([3, 9, 20, None, None, 15, 7],))
    tests.append(([1, None, 2],))
    tests.append(([],))
    tests.append(([0],))
    return tests
