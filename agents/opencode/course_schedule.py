def solve(num_courses, prerequisites):
    from collections import deque
    indeg = [0] * num_courses
    adj = [[] for _ in range(num_courses)]
    for a, b in prerequisites:
        adj[b].append(a)
        indeg[a] += 1
    q = deque(i for i in range(num_courses) if indeg[i] == 0)
    done = 0
    while q:
        n = q.popleft()
        done += 1
        for nb in adj[n]:
            indeg[nb] -= 1
            if indeg[nb] == 0:
                q.append(nb)
    return done == num_courses
