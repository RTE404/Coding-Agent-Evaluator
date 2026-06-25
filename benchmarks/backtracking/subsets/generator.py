import random


def generate_tests(num_tests: int = 30) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(0, 6)
        nums = random.sample(range(-10, 11), n)
        tests.append((nums,))
    tests.append(([1, 2, 3],))
    tests.append(([0],))
    tests.append(([],))
    return tests
