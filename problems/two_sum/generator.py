import random

def generate_tests(num_tests=100):
    tests = []
    for _ in range(num_tests):
        length = random.randint(2, 50)
        nums = [random.randint(1, 100) for _ in range(length)]
        # Pick two distinct indices to form a valid target
        i, j = random.sample(range(length), 2)
        target = nums[i] + nums[j]
        # Tuple of args: (nums, target)
        tests.append((nums, target))
    return tests
