import random


def generate_tests(num_tests: int = 80) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(2, 20)
        num_prereqs = random.randint(0, n * 2)
        prereqs = []
        seen = set()
        for _ in range(num_prereqs):
            a = random.randint(0, n - 1)
            b = random.randint(0, n - 1)
            if a != b and (a, b) not in seen:
                prereqs.append([a, b])
                seen.add((a, b))
        tests.append((n, prereqs))
    tests.append((2, [[1, 0]]))
    tests.append((2, [[1, 0], [0, 1]]))
    tests.append((1, []))
    tests.append((4, [[1,0],[2,0],[3,1],[3,2]]))
    return tests
