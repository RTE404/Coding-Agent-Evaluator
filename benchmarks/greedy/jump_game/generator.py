import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 100)
        nums = [random.randint(0, 10) for _ in range(n)]
        tests.append((nums,))
    tests.append(([2, 3, 1, 1, 4],))
    tests.append(([3, 2, 1, 0, 4],))
    tests.append(([0],))
    tests.append(([1],))
    tests.append(([0, 1],))
    return tests
