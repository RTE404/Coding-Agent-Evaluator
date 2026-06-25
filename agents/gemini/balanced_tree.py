from collections import deque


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
