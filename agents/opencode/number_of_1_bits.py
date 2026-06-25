def solve(n):
    return sum(int(b) for b in bin(n)[2:])
