import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(0, 500)
        nums = [random.choice([0, 0, random.randint(1, 100)]) for _ in range(n)]
        tests.append((nums,))
    tests.append(([0, 0, 0],))
    tests.append(([1, 2, 3],))
    tests.append(([],))
    tests.append(([0, 1, 0, 3, 12],))
    return tests
