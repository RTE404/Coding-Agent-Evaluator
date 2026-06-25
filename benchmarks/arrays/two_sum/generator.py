import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        length = random.randint(2, 200)
        nums = [random.randint(-1000, 1000) for _ in range(length)]
        # Guarantee a valid pair exists
        i, j = random.sample(range(length), 2)
        target = nums[i] + nums[j]
        tests.append((nums, target))
    # Edge cases
    tests.append(([3, 3], 6))
    tests.append(([0, 0], 0))
    tests.append(([-1, -2, -3, -4], -6))
    return tests
