import random


def generate_tests(num_tests: int = 20) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 5)
        nums = random.sample(range(-5, 6), n)
        tests.append((nums,))
    tests.append(([1, 2, 3],))
    tests.append(([0, 1],))
    tests.append(([1],))
    return tests
