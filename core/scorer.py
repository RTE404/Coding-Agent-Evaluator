def print_leaderboard(agent_scores):
    """
    agent_scores is a dict mapping agent name to another dict:
    {
       'Claude': {'Correctness': 99.8, 'Optimality': 100, 'Runtime': 93.1, 'Quality': 89.2, 'Final': 96.0},
       ...
    }
    """
    print("=" * 50)
    print("CODING AGENT EVALUATION RESULTS")
    print("=" * 31)
    print()
    print(f"{'Agent':<12} {'Correctness':<12} {'Optimality':<11} {'Runtime':<8} {'Quality':<8} {'Final':<8}")
    print()
    
    # Sort by final score descending
    sorted_agents = sorted(agent_scores.items(), key=lambda x: x[1]['Final'], reverse=True)
    
    for agent, scores in sorted_agents:
        corr = scores.get('Correctness', 0)
        opt = scores.get('Optimality', 0)
        run = scores.get('Runtime', 0)
        qual = scores.get('Quality', 0)
        final = scores.get('Final', 0)
        
        print(f"{agent:<12} {corr:<12.1f} {opt:<11.1f} {run:<8.1f} {qual:<8.1f} {final:<8.1f}")
        
    print()
    print("=" * 50)
    if sorted_agents:
        print(f"WINNER: {sorted_agents[0][0]}")
    print("=" * 14)
