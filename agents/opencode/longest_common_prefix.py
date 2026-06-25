def solve(strs):
    if not strs:
        return ""
    result = ""
    for i, c in enumerate(strs[0]):
        for s in strs[1:]:
            if i >= len(s) or s[i] != c:
                return result
        result += c
    return result
