import random
import string


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        length = random.randint(1, 500)
        s = "".join(random.choices("abcdefghij", k=length))
        tests.append((s,))
    tests.append(("leetcode",))
    tests.append(("aabb",))
    tests.append(("a",))
    tests.append(("z",))
    return tests
