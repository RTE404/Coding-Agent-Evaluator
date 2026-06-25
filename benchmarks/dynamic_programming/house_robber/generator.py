import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 100)
        nums = [random.randint(0, 400) for _ in range(n)]
        tests.append((nums,))
    tests.append(([1, 2, 3, 1],))
    tests.append(([2, 7, 9, 3, 1],))
    tests.append(([0],))
    return tests
