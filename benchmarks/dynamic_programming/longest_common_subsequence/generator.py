import random
import string


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        m = random.randint(1, 50)
        n = random.randint(1, 50)
        text1 = "".join(random.choices("abcde", k=m))
        text2 = "".join(random.choices("abcde", k=n))
        tests.append((text1, text2))
    tests.append(("abcde", "ace"))
    tests.append(("abc", "abc"))
    tests.append(("abc", "def"))
    tests.append(("", ""))
    return tests
