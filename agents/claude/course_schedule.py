from collections import deque


def solve(num_courses, prerequisites):
    in_deg = [0] * num_courses
    adj = [[] for _ in range(num_courses)]
    for a, b in prerequisites:
        adj[b].append(a)
        in_deg[a] += 1
    queue = deque(i for i in range(num_courses) if in_deg[i] == 0)
    done = 0
    while queue:
        node = queue.popleft()
        done += 1
        for nb in adj[node]:
            in_deg[nb] -= 1
            if in_deg[nb] == 0:
                queue.append(nb)
    return done == num_courses
