import random


def generate_tests(num_tests: int = 100) -> list:
    tests = []
    for _ in range(num_tests):
        n = random.randint(0, 20)
        intervals = []
        t = 0
        for _ in range(n):
            start = t + random.randint(0, 3)
            end = start + random.randint(1, 5)
            if random.random() < 0.3 and intervals:
                start = random.randint(intervals[-1][0], intervals[-1][1])
            intervals.append([start, end])
            t = end
        random.shuffle(intervals)
        tests.append((intervals,))
    tests.append(([[0, 30], [5, 10], [15, 20]],))
    tests.append(([[7, 10], [2, 4]],))
    tests.append(([],))
    return tests
