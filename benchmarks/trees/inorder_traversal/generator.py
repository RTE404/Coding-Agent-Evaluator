import random


def _random_tree(n: int) -> list:
    if n == 0:
        return []
    vals = [random.randint(-100, 100)]
    for _ in range(n - 1):
        vals.append(random.choice([random.randint(-100, 100), None, None]))
    return vals


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(0, 15)
        tests.append((_random_tree(n),))
    tests.append(([1, None, 2, None, None, 3],))
    tests.append(([],))
    tests.append(([1],))
    tests.append(([1, 2, 3],))
    return tests
