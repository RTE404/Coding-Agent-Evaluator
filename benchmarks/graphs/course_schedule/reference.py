from collections import deque


def solve(num_courses: int, prerequisites: list[list[int]]) -> bool:
    """O(V+E) BFS topological sort (Kahn's algorithm)."""
    in_degree = [0] * num_courses
    adj = [[] for _ in range(num_courses)]
    for a, b in prerequisites:
        adj[b].append(a)
        in_degree[a] += 1

    queue = deque(i for i in range(num_courses) if in_degree[i] == 0)
    completed = 0
    while queue:
        node = queue.popleft()
        completed += 1
        for neighbour in adj[node]:
            in_degree[neighbour] -= 1
            if in_degree[neighbour] == 0:
                queue.append(neighbour)
    return completed == num_courses
