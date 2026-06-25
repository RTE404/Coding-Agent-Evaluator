def generate_tests(num_tests: int = 45) -> list:
    # All distinct values n=1..45
    return [(n,) for n in range(1, 46)]
