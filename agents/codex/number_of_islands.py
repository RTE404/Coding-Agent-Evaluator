def solve(grid):
    if not grid:
        return 0
    grid = [list(row) for row in grid]
    rows, cols = len(grid), len(grid[0])
    visited = [[False] * cols for _ in range(rows)]
    count = 0

    def bfs(r, c):
        from collections import deque
        q = deque([(r, c)])
        visited[r][c] = True
        while q:
            x, y = q.popleft()
            grid[x][y] = "0"
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == "1" and not visited[nx][ny]:
                    visited[nx][ny] = True
                    q.append((nx, ny))

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and not visited[r][c]:
                bfs(r, c)
                count += 1
    return count
