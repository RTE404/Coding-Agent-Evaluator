import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 50)
        nums = sorted(random.sample(range(-1000, 1001), n))
        k = random.randint(0, n - 1)
        rotated = nums[n - k:] + nums[:n - k]
        tests.append((rotated,))
    tests.append(([3, 4, 5, 1, 2],))
    tests.append(([4, 5, 6, 7, 0, 1, 2],))
    tests.append(([11, 13, 15, 17],))
    tests.append(([1],))
    return tests
