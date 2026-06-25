def solve(image, sr, sc, color):
    img = [row[:] for row in image]
    orig = img[sr][sc]
    if orig == color:
        return img
    rows, cols = len(img), len(img[0])
    from collections import deque
    q = deque([(sr, sc)])
    while q:
        r, c = q.popleft()
        if img[r][c] == orig:
            img[r][c] = color
            for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and img[nr][nc] == orig:
                    q.append((nr, nc))
    return img
