import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n_pairs = random.randint(1, 15)
        pairs = [random.randint(-1000, 1000) for _ in range(n_pairs)]
        unique = random.randint(-1000, 1000)
        while unique in pairs:
            unique = random.randint(-1000, 1000)
        nums = pairs + pairs + [unique]
        random.shuffle(nums)
        tests.append((nums,))
    tests.append(([2, 2, 1],))
    tests.append(([4, 1, 2, 1, 2],))
    tests.append(([1],))
    return tests
