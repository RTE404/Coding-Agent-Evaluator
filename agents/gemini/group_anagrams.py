from collections import defaultdict


def solve(strs):
    table = defaultdict(list)
    for word in strs:
        key = "".join(sorted(word))
        table[key].append(word)
    return [sorted(v) for v in table.values()]
