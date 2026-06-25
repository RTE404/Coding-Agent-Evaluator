def solve(n):
    memo = {}

    def dp(i):
        if i <= 1:
            return 1
        if i not in memo:
            memo[i] = dp(i - 1) + dp(i - 2)
        return memo[i]

    return dp(n)
