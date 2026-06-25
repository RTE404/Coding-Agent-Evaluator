import random
import string


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(1, 50)
        strs = []
        for _ in range(n):
            chars = list(random.choices(string.ascii_lowercase, k=random.randint(1, 10)))
            strs.append("".join(chars))
            if random.random() < 0.4:
                strs.append("".join(random.sample(chars, len(chars))))
        tests.append((strs,))
    tests.append((["eat", "tea", "tan", "ate", "nat", "bat"],))
    tests.append(([""],))
    tests.append((["a"],))
    return tests
