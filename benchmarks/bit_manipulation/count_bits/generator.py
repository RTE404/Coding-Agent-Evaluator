import random


def generate_tests(num_tests: int = 100) -> list:
    tests = [(n,) for n in random.sample(range(0, 10001), min(num_tests - 4, 10000))]
    tests.append((0,))
    tests.append((1,))
    tests.append((2,))
    tests.append((5,))
    return tests
