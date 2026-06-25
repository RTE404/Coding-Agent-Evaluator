from collections import deque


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
