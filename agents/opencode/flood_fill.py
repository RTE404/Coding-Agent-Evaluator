def solve(image, sr, sc, color):
    img = [row[:] for row in image]
    orig = img[sr][sc]
    if orig == color:
        return img

    def fill(r, c):
        if r < 0 or r >= len(img) or c < 0 or c >= len(img[0]):
            return
        if img[r][c] != orig:
            return
        img[r][c] = color
        fill(r + 1, c)
        fill(r - 1, c)
        fill(r, c + 1)
        fill(r, c - 1)

    fill(sr, sc)
    return img
