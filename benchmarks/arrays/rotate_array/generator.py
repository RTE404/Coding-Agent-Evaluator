import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 500)
        nums = [random.randint(-100, 100) for _ in range(n)]
        k = random.randint(0, n * 2)
        tests.append((nums, k))
    # Edge cases
    tests.append(([1, 2, 3, 4, 5], 0))
    tests.append(([1, 2, 3, 4, 5], 5))
    tests.append(([1], 99))
    return tests
