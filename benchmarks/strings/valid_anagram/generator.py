import random
import string


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        length = random.randint(1, 500)
        chars = [random.choice(string.ascii_lowercase) for _ in range(length)]
        s = "".join(chars)
        if random.random() < 0.6:
            t = "".join(random.sample(chars, len(chars)))
        else:
            t = "".join(random.choice(string.ascii_lowercase) for _ in range(random.randint(1, 500)))
        tests.append((s, t))
    tests.append(("", ""))
    tests.append(("a", "a"))
    tests.append(("ab", "ba"))
    tests.append(("rat", "car"))
    return tests
