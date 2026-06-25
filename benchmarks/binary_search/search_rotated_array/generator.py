import random


def _rotated(arr: list, k: int) -> list:
    n = len(arr)
    k = k % n if n else 0
    return arr[n - k:] + arr[:n - k]


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 50)
        nums = sorted(random.sample(range(-1000, 1001), n))
        k = random.randint(0, n - 1)
        rotated = _rotated(nums, k)
        if random.random() < 0.7:
            target = random.choice(rotated)
        else:
            target = random.randint(-1100, 1100)
        tests.append((rotated, target))
    tests.append(([4, 5, 6, 7, 0, 1, 2], 0))
    tests.append(([4, 5, 6, 7, 0, 1, 2], 3))
    tests.append(([1], 0))
    tests.append(([1], 1))
    return tests
