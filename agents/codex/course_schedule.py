def solve(num_courses, prerequisites):
    graph = [[] for _ in range(num_courses)]
    for a, b in prerequisites:
        graph[b].append(a)
    WHITE, GRAY, BLACK = 0, 1, 2
    color = [WHITE] * num_courses

    def dfs(node):
        color[node] = GRAY
        for nb in graph[node]:
            if color[nb] == GRAY:
                return False
            if color[nb] == WHITE and not dfs(nb):
                return False
        color[node] = BLACK
        return True

    return all(dfs(i) for i in range(num_courses) if color[i] == WHITE)
