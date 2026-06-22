def evaluate_correctness(reference_results, agent_results):
    """
    Compare agent results against reference results.
    Each result is a tuple: (return_val, runtime, peak_memory, error)
    """
    if not reference_results or not agent_results:
        return 0.0
        
    passed = 0
    total = len(reference_results)
    
    for ref, agent in zip(reference_results, agent_results):
        ref_val, _, _, ref_err = ref
        agent_val, _, _, agent_err = agent
        
        if agent_err is None and agent_val == ref_val:
            passed += 1
            
    return (passed / total) * 100
