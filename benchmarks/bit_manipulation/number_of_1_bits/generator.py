import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(0, 2**32 - 1)
        tests.append((n,))
    tests.append((0,))
    tests.append((1,))
    tests.append((2147483645,))
    tests.append((4294967295,))
    return tests
