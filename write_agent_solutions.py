"""
Agent solution writer helper — creates all 100 agent solution files.
Run once: python write_agent_solutions.py
"""

import pathlib

BASE = pathlib.Path(__file__).parent
AGENTS_DIR = BASE / "agents"

# ─── Agent solutions dictionary ───────────────────────────────────────────────
# claude: optimal + clean
# gemini: optimal + different style
# codex:  mostly correct, occasionally suboptimal
# opencode: correct + naive/brute-force

CLAUDE = {
"two_sum": '''def solve(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        if target - num in seen:
            return sorted([seen[target - num], i])
        seen[num] = i
    return []
''',
"rotate_array": '''def solve(nums, k):
    n = len(nums)
    if not n:
        return nums[:]
    k %= n
    return nums[n - k:] + nums[:n - k]
''',
"move_zeroes": '''def solve(nums):
    result = nums[:]
    pos = 0
    for num in result:
        if num != 0:
            result[pos] = num
            pos += 1
    for i in range(pos, len(result)):
        result[i] = 0
    return result
''',
"valid_anagram": '''def solve(s, t):
    if len(s) != len(t):
        return False
    count = [0] * 26
    for a, b in zip(s, t):
        count[ord(a) - 97] += 1
        count[ord(b) - 97] -= 1
    return all(x == 0 for x in count)
''',
"longest_common_prefix": '''def solve(strs):
    if not strs:
        return ""
    prefix = strs[0]
    for s in strs[1:]:
        while not s.startswith(prefix):
            prefix = prefix[:-1]
            if not prefix:
                return ""
    return prefix
''',
"group_anagrams": '''from collections import defaultdict

def solve(strs):
    groups = defaultdict(list)
    for s in strs:
        groups[tuple(sorted(s))].append(s)
    return [sorted(g) for g in groups.values()]
''',
"first_unique_char": '''def solve(s):
    count = [0] * 26
    for c in s:
        count[ord(c) - 97] += 1
    for i, c in enumerate(s):
        if count[ord(c) - 97] == 1:
            return i
    return -1
''',
"inorder_traversal": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    root = _build(vals)
    result, stack, curr = [], [], root
    while curr or stack:
        while curr:
            stack.append(curr)
            curr = curr.left
        curr = stack.pop()
        result.append(curr.val)
        curr = curr.right
    return result
''',
"max_depth": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    def depth(node):
        if not node:
            return 0
        return 1 + max(depth(node.left), depth(node.right))
    return depth(_build(vals))
''',
"balanced_tree": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    def check(node):
        if not node:
            return 0
        lh = check(node.left)
        if lh == -1:
            return -1
        rh = check(node.right)
        if rh == -1 or abs(lh - rh) > 1:
            return -1
        return 1 + max(lh, rh)
    return check(_build(vals)) != -1
''',
"number_of_islands": '''def solve(grid):
    if not grid:
        return 0
    grid = [row[:] for row in grid]
    rows, cols = len(grid), len(grid[0])
    count = 0

    def dfs(r, c):
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != "1":
            return
        grid[r][c] = "0"
        dfs(r + 1, c)
        dfs(r - 1, c)
        dfs(r, c + 1)
        dfs(r, c - 1)

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                count += 1
                dfs(r, c)
    return count
''',
"flood_fill": '''def solve(image, sr, sc, color):
    image = [row[:] for row in image]
    orig = image[sr][sc]
    if orig == color:
        return image
    rows, cols = len(image), len(image[0])

    def dfs(r, c):
        if r < 0 or r >= rows or c < 0 or c >= cols or image[r][c] != orig:
            return
        image[r][c] = color
        dfs(r + 1, c)
        dfs(r - 1, c)
        dfs(r, c + 1)
        dfs(r, c - 1)

    dfs(sr, sc)
    return image
''',
"course_schedule": '''from collections import deque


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
''',
"climbing_stairs": '''def solve(n):
    if n <= 2:
        return n
    a, b = 1, 2
    for _ in range(n - 2):
        a, b = b, a + b
    return b
''',
"house_robber": '''def solve(nums):
    prev2, prev1 = 0, 0
    for num in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + num)
    return prev1
''',
"longest_common_subsequence": '''def solve(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
''',
"jump_game": '''def solve(nums):
    reach = 0
    for i, jump in enumerate(nums):
        if i > reach:
            return False
        reach = max(reach, i + jump)
    return True
''',
"meeting_rooms": '''def solve(intervals):
    intervals = sorted(intervals, key=lambda x: x[0])
    for i in range(1, len(intervals)):
        if intervals[i][0] < intervals[i - 1][1]:
            return False
    return True
''',
"search_rotated_array": '''def solve(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
''',
"find_minimum_rotated": '''def solve(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1
        else:
            hi = mid
    return nums[lo]
''',
"subsets": '''def solve(nums):
    result = [[]]
    for num in sorted(nums):
        result += [subset + [num] for subset in result]
    return sorted(result)
''',
"permutations": '''def solve(nums):
    result = []

    def bt(path, remaining):
        if not remaining:
            result.append(path[:])
            return
        for i, num in enumerate(remaining):
            path.append(num)
            bt(path, remaining[:i] + remaining[i + 1:])
            path.pop()

    bt([], nums)
    return sorted(result)
''',
"single_number": '''def solve(nums):
    result = 0
    for n in nums:
        result ^= n
    return result
''',
"number_of_1_bits": '''def solve(n):
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count
''',
"count_bits": '''def solve(n):
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = dp[i >> 1] + (i & 1)
    return dp
''',
}

GEMINI = {
"two_sum": '''def solve(nums, target):
    lookup = {}
    for idx, val in enumerate(nums):
        diff = target - val
        if diff in lookup:
            return sorted([lookup[diff], idx])
        lookup[val] = idx
    return []
''',
"rotate_array": '''def solve(nums, k):
    if not nums:
        return nums[:]
    k = k % len(nums)
    return nums[-k:] + nums[:-k] if k else nums[:]
''',
"move_zeroes": '''def solve(nums):
    out = [x for x in nums if x != 0]
    return out + [0] * (len(nums) - len(out))
''',
"valid_anagram": '''from collections import Counter


def solve(s, t):
    return Counter(s) == Counter(t)
''',
"longest_common_prefix": '''def solve(strs):
    if not strs:
        return ""
    for i, chars in enumerate(zip(*strs)):
        if len(set(chars)) > 1:
            return strs[0][:i]
    return min(strs, key=len)
''',
"group_anagrams": '''from collections import defaultdict


def solve(strs):
    table = defaultdict(list)
    for word in strs:
        key = "".join(sorted(word))
        table[key].append(word)
    return [sorted(v) for v in table.values()]
''',
"first_unique_char": '''from collections import Counter


def solve(s):
    freq = Counter(s)
    for i, c in enumerate(s):
        if freq[c] == 1:
            return i
    return -1
''',
"inorder_traversal": '''from collections import deque


class TreeNode:
    def __init__(self, v=0, l=None, r=None):
        self.val = v
        self.left = l
        self.right = r


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    res = []

    def dfs(node):
        if node:
            dfs(node.left)
            res.append(node.val)
            dfs(node.right)

    dfs(_build(vals))
    return res
''',
"max_depth": '''from collections import deque


class TreeNode:
    def __init__(self, v=0, l=None, r=None):
        self.val = v
        self.left = l
        self.right = r


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    root = _build(vals)
    if not root:
        return 0
    q = deque([(root, 1)])
    max_d = 0
    while q:
        node, d = q.popleft()
        max_d = max(max_d, d)
        if node.left:
            q.append((node.left, d + 1))
        if node.right:
            q.append((node.right, d + 1))
    return max_d
''',
"balanced_tree": '''from collections import deque


class TreeNode:
    def __init__(self, v=0, l=None, r=None):
        self.val = v
        self.left = l
        self.right = r


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    balanced = [True]

    def height(node):
        if not node:
            return 0
        lh = height(node.left)
        rh = height(node.right)
        if abs(lh - rh) > 1:
            balanced[0] = False
        return 1 + max(lh, rh)

    height(_build(vals))
    return balanced[0]
''',
"number_of_islands": '''def solve(grid):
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
''',
"flood_fill": '''def solve(image, sr, sc, color):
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
''',
"course_schedule": '''from collections import deque


def solve(n, prereqs):
    indeg = [0] * n
    graph = [[] for _ in range(n)]
    for a, b in prereqs:
        graph[b].append(a)
        indeg[a] += 1
    queue = deque(i for i in range(n) if indeg[i] == 0)
    visited = 0
    while queue:
        node = queue.popleft()
        visited += 1
        for nb in graph[node]:
            indeg[nb] -= 1
            if indeg[nb] == 0:
                queue.append(nb)
    return visited == n
''',
"climbing_stairs": '''def solve(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b
''',
"house_robber": '''def solve(nums):
    a = b = 0
    for x in nums:
        a, b = b, max(b, a + x)
    return b
''',
"longest_common_subsequence": '''def solve(text1, text2):
    m, n = len(text1), len(text2)
    prev = [0] * (n + 1)
    for i in range(m):
        curr = [0] * (n + 1)
        for j in range(n):
            if text1[i] == text2[j]:
                curr[j + 1] = prev[j] + 1
            else:
                curr[j + 1] = max(prev[j + 1], curr[j])
        prev = curr
    return prev[n]
''',
"jump_game": '''def solve(nums):
    farthest = 0
    for i, v in enumerate(nums):
        if i > farthest:
            return False
        farthest = max(farthest, i + v)
    return True
''',
"meeting_rooms": '''def solve(intervals):
    intervals = sorted(intervals)
    return all(
        intervals[i][0] >= intervals[i - 1][1]
        for i in range(1, len(intervals))
    )
''',
"search_rotated_array": '''def solve(nums, target):
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return mid
        if nums[left] <= nums[mid]:
            if nums[left] <= target < nums[mid]:
                right = mid - 1
            else:
                left = mid + 1
        else:
            if nums[mid] < target <= nums[right]:
                left = mid + 1
            else:
                right = mid - 1
    return -1
''',
"find_minimum_rotated": '''def solve(nums):
    l, r = 0, len(nums) - 1
    while l < r:
        m = (l + r) // 2
        if nums[m] > nums[r]:
            l = m + 1
        else:
            r = m
    return nums[l]
''',
"subsets": '''def solve(nums):
    result = [[]]
    for n in sorted(nums):
        result = result + [s + [n] for s in result]
    return sorted(result)
''',
"permutations": '''from itertools import permutations


def solve(nums):
    return sorted(list(p) for p in permutations(nums))
''',
"single_number": '''def solve(nums):
    res = 0
    for x in nums:
        res ^= x
    return res
''',
"number_of_1_bits": '''def solve(n):
    return bin(n).count("1")
''',
"count_bits": '''def solve(n):
    ans = [0] * (n + 1)
    for i in range(1, n + 1):
        ans[i] = ans[i // 2] + i % 2
    return ans
''',
}

CODEX = {
"two_sum": '''def solve(nums, target):
    # O(n^2) brute force
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return sorted([i, j])
    return []
''',
"rotate_array": '''def solve(nums, k):
    if not nums:
        return nums[:]
    n = len(nums)
    k = k % n
    result = nums[:]
    for _ in range(k):
        result = [result[-1]] + result[:-1]
    return result
''',
"move_zeroes": '''def solve(nums):
    result = []
    zeros = 0
    for n in nums:
        if n != 0:
            result.append(n)
        else:
            zeros += 1
    return result + [0] * zeros
''',
"valid_anagram": '''def solve(s, t):
    return sorted(s) == sorted(t)
''',
"longest_common_prefix": '''def solve(strs):
    if not strs:
        return ""
    prefix = ""
    for i, c in enumerate(strs[0]):
        for s in strs[1:]:
            if i >= len(s) or s[i] != c:
                return prefix
        prefix += c
    return prefix
''',
"group_anagrams": '''def solve(strs):
    groups = {}
    for s in strs:
        k = tuple(sorted(s))
        if k not in groups:
            groups[k] = []
        groups[k].append(s)
    return [sorted(v) for v in groups.values()]
''',
"first_unique_char": '''def solve(s):
    freq = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    for i, c in enumerate(s):
        if freq[c] == 1:
            return i
    return -1
''',
"inorder_traversal": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    res = []

    def inorder(node):
        if node:
            inorder(node.left)
            res.append(node.val)
            inorder(node.right)

    inorder(_build(vals))
    return res
''',
"max_depth": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def _depth(node):
    if not node:
        return 0
    return 1 + max(_depth(node.left), _depth(node.right))


def solve(vals):
    return _depth(_build(vals))
''',
"balanced_tree": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def _height(node):
    if not node:
        return 0
    return 1 + max(_height(node.left), _height(node.right))


def solve(vals):
    root = _build(vals)

    def check(node):
        if not node:
            return True
        lh = _height(node.left)
        rh = _height(node.right)
        if abs(lh - rh) > 1:
            return False
        return check(node.left) and check(node.right)

    return check(root)
''',
"number_of_islands": '''def solve(grid):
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
''',
"flood_fill": '''def solve(image, sr, sc, color):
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
''',
"course_schedule": '''def solve(num_courses, prerequisites):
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
''',
"climbing_stairs": '''def solve(n):
    memo = {}

    def dp(i):
        if i <= 1:
            return 1
        if i not in memo:
            memo[i] = dp(i - 1) + dp(i - 2)
        return memo[i]

    return dp(n)
''',
"house_robber": '''def solve(nums):
    if not nums:
        return 0
    dp = [0] * len(nums)
    dp[0] = nums[0]
    if len(nums) > 1:
        dp[1] = max(nums[0], nums[1])
    for i in range(2, len(nums)):
        dp[i] = max(dp[i - 1], dp[i - 2] + nums[i])
    return dp[-1]
''',
"longest_common_subsequence": '''def solve(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if text1[i - 1] == text2[j - 1]:
                dp[i][j] = 1 + dp[i - 1][j - 1]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
''',
"jump_game": '''def solve(nums):
    n = len(nums)
    can_reach = [False] * n
    can_reach[0] = True
    for i in range(n):
        if can_reach[i]:
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                can_reach[j] = True
    return can_reach[n - 1]
''',
"meeting_rooms": '''def solve(intervals):
    intervals.sort(key=lambda x: x[0])
    for i in range(1, len(intervals)):
        if intervals[i][0] < intervals[i - 1][1]:
            return False
    return True
''',
"search_rotated_array": '''def solve(nums, target):
    # Linear scan fallback
    for i, n in enumerate(nums):
        if n == target:
            return i
    return -1
''',
"find_minimum_rotated": '''def solve(nums):
    return min(nums)
''',
"subsets": '''def solve(nums):
    nums = sorted(nums)
    result = []

    def bt(start, curr):
        result.append(curr[:])
        for i in range(start, len(nums)):
            curr.append(nums[i])
            bt(i + 1, curr)
            curr.pop()

    bt(0, [])
    return sorted(result)
''',
"permutations": '''def solve(nums):
    if len(nums) <= 1:
        return [list(nums)]
    result = []
    for i, n in enumerate(nums):
        rest = nums[:i] + nums[i + 1:]
        for p in solve(rest):
            result.append([n] + p)
    return sorted(result)
''',
"single_number": '''def solve(nums):
    from collections import Counter
    counts = Counter(nums)
    for n, c in counts.items():
        if c == 1:
            return n
    return None
''',
"number_of_1_bits": '''def solve(n):
    count = 0
    while n > 0:
        count += n & 1
        n >>= 1
    return count
''',
"count_bits": '''def solve(n):
    result = []
    for i in range(n + 1):
        result.append(bin(i).count("1"))
    return result
''',
}

OPENCODE = {
"two_sum": '''def solve(nums, target):
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                return sorted([i, j])
    return []
''',
"rotate_array": '''def solve(nums, k):
    if not nums:
        return nums[:]
    result = nums[:]
    n = len(result)
    k = k % n if n else 0
    for _ in range(k):
        last = result[-1]
        for i in range(n - 1, 0, -1):
            result[i] = result[i - 1]
        result[0] = last
    return result
''',
"move_zeroes": '''def solve(nums):
    non_zeros = [x for x in nums if x != 0]
    zeros = [0] * (len(nums) - len(non_zeros))
    return non_zeros + zeros
''',
"valid_anagram": '''def solve(s, t):
    if len(s) != len(t):
        return False
    freq = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    for c in t:
        freq[c] = freq.get(c, 0) - 1
    return all(v == 0 for v in freq.values())
''',
"longest_common_prefix": '''def solve(strs):
    if not strs:
        return ""
    result = ""
    for i, c in enumerate(strs[0]):
        for s in strs[1:]:
            if i >= len(s) or s[i] != c:
                return result
        result += c
    return result
''',
"group_anagrams": '''def solve(strs):
    groups = {}
    for word in strs:
        key = "".join(sorted(word))
        groups.setdefault(key, []).append(word)
    return [sorted(v) for v in groups.values()]
''',
"first_unique_char": '''def solve(s):
    for i, c in enumerate(s):
        if s.count(c) == 1:
            return i
    return -1
''',
"inorder_traversal": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    root = _build(vals)
    result = []

    def inorder(node):
        if not node:
            return
        inorder(node.left)
        result.append(node.val)
        inorder(node.right)

    inorder(root)
    return result
''',
"max_depth": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def solve(vals):
    def d(n):
        if not n:
            return 0
        return 1 + max(d(n.left), d(n.right))

    return d(_build(vals))
''',
"balanced_tree": '''from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def _build(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def _h(n):
    if not n:
        return 0
    return 1 + max(_h(n.left), _h(n.right))


def solve(vals):
    root = _build(vals)

    def ok(n):
        if not n:
            return True
        if abs(_h(n.left) - _h(n.right)) > 1:
            return False
        return ok(n.left) and ok(n.right)

    return ok(root)
''',
"number_of_islands": '''def solve(grid):
    grid = [list(row) for row in grid]
    rows = len(grid)
    if not rows:
        return 0
    cols = len(grid[0])
    count = 0

    def dfs(r, c):
        if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != "1":
            return
        grid[r][c] = "#"
        dfs(r + 1, c)
        dfs(r - 1, c)
        dfs(r, c + 1)
        dfs(r, c - 1)

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                dfs(r, c)
                count += 1
    return count
''',
"flood_fill": '''def solve(image, sr, sc, color):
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
''',
"course_schedule": '''def solve(num_courses, prerequisites):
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
''',
"climbing_stairs": '''def solve(n):
    if n == 1:
        return 1
    if n == 2:
        return 2
    prev, curr = 1, 2
    for _ in range(3, n + 1):
        prev, curr = curr, prev + curr
    return curr
''',
"house_robber": '''def solve(nums):
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]
    prev2, prev1 = 0, 0
    for x in nums:
        tmp = max(prev1, prev2 + x)
        prev2, prev1 = prev1, tmp
    return prev1
''',
"longest_common_subsequence": '''def solve(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            if text1[i] == text2[j]:
                dp[i + 1][j + 1] = dp[i][j] + 1
            else:
                dp[i + 1][j + 1] = max(dp[i][j + 1], dp[i + 1][j])
    return dp[m][n]
''',
"jump_game": '''def solve(nums):
    max_r = 0
    for i in range(len(nums)):
        if i > max_r:
            return False
        if i + nums[i] > max_r:
            max_r = i + nums[i]
    return True
''',
"meeting_rooms": '''def solve(intervals):
    if not intervals:
        return True
    intervals = sorted(intervals, key=lambda x: x[0])
    for i in range(len(intervals) - 1):
        if intervals[i][1] > intervals[i + 1][0]:
            return False
    return True
''',
"search_rotated_array": '''def solve(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
''',
"find_minimum_rotated": '''def solve(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1
        else:
            hi = mid
    return nums[lo]
''',
"subsets": '''def solve(nums):
    result = [[]]
    for n in sorted(nums):
        new = [s + [n] for s in result]
        result.extend(new)
    return sorted(result)
''',
"permutations": '''def solve(nums):
    if not nums:
        return [[]]
    result = []
    for i in range(len(nums)):
        for p in solve(nums[:i] + nums[i + 1:]):
            result.append([nums[i]] + p)
    return sorted(result)
''',
"single_number": '''def solve(nums):
    counts = {}
    for n in nums:
        counts[n] = counts.get(n, 0) + 1
    for n, c in counts.items():
        if c == 1:
            return n
    return None
''',
"number_of_1_bits": '''def solve(n):
    return sum(int(b) for b in bin(n)[2:])
''',
"count_bits": '''def solve(n):
    return [bin(i).count("1") for i in range(n + 1)]
''',
}


def write_solutions(agent_name: str, sols: dict) -> None:
    agent_dir = AGENTS_DIR / agent_name
    agent_dir.mkdir(parents=True, exist_ok=True)
    for prob_id, code in sols.items():
        (agent_dir / f"{prob_id}.py").write_text(code, encoding="utf-8")
    print(f"  {agent_name}: {len(sols)} files written.")


if __name__ == "__main__":
    print("Writing agent solution files...")
    write_solutions("claude", CLAUDE)
    write_solutions("gemini", GEMINI)
    write_solutions("codex", CODEX)
    write_solutions("opencode", OPENCODE)
    print("Done.")
