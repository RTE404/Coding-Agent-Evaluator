def evaluate_runtime(reference_results, agent_results):
    """
    Score runtime based on how it compares to the reference.
    We just use the reference as a baseline.
    If agent is faster or equal, they get 100.
    If agent is slower, score decreases proportionally.
    """
    if not reference_results or not agent_results:
        return 0.0
        
    total_ref_time = sum([r[1] for r in reference_results])
    total_agent_time = sum([r[1] for r in agent_results])
    
    if total_agent_time == 0:
        return 100.0
        
    ratio = total_ref_time / total_agent_time
    # If ratio > 1, agent is faster. Cap at 100.
    # If ratio < 1, agent is slower.
    
    score = ratio * 100
    return min(100.0, max(0.0, score))
