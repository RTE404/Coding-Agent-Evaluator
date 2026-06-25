def solve(image, sr, sc, color):
    img = [row[:] for row in image]
    orig, rows, cols = img[sr][sc], len(img), len(img[0])
    if orig == color:
        return img
    stack = [(sr, sc)]
    while stack:
        r, c = stack.pop()
        if 0 <= r < rows and 0 <= c < cols and img[r][c] == orig:
            img[r][c] = color
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return img
