def solve(grid):
    if not grid:
        return 0
    g = [list(row) for row in grid]
    rows, cols, cnt = len(g), len(g[0]), 0

    def sink(r, c):
        stack = [(r, c)]
        while stack:
            x, y = stack.pop()
            if 0 <= x < rows and 0 <= y < cols and g[x][y] == "1":
                g[x][y] = "0"
                stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]

    for r in range(rows):
        for c in range(cols):
            if g[r][c] == "1":
                cnt += 1
                sink(r, c)
    return cnt
