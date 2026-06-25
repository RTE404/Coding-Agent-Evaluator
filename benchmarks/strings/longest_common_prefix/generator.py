import random
import string


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        prefix_len = random.randint(0, 10)
        prefix = "".join(random.choices(string.ascii_lowercase, k=prefix_len))
        n = random.randint(1, 20)
        strs = [prefix + "".join(random.choices(string.ascii_lowercase, k=random.randint(0, 10))) for _ in range(n)]
        tests.append((strs,))
    tests.append((["flower", "flow", "flight"],))
    tests.append((["dog", "racecar", "car"],))
    tests.append(([""],))
    tests.append((["a"],))
    return tests
