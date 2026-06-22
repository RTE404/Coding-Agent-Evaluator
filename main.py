import os
import concurrent.futures
from dotenv import load_dotenv

# Load env variables before other imports so evaluators pick up API keys
load_dotenv()

from core.loader import load_problem_metadata, load_module_from_path, get_agents
from core.runner import run_tests_concurrently
from core.scorer import print_leaderboard
from evaluators.correctness import evaluate_correctness
from evaluators.optimality import evaluate_optimality
from evaluators.runtime import evaluate_runtime
from evaluators.quality import evaluate_quality

def evaluate_agent(agent, problems_data, agents_dir="agents"):
    print(f"Evaluating {agent}...")
    
    agent_total_corr = 0
    agent_total_opt = 0
    agent_total_run = 0
    agent_total_qual = 0
    
    num_problems = len(problems_data)
    if num_problems == 0:
        return agent, {'Correctness': 0, 'Optimality': 0, 'Runtime': 0, 'Quality': 0, 'Final': 0}
        
    for prob in problems_data:
        prob_id = prob['id']
        agent_solution_path = os.path.join(agents_dir, agent, f"{prob_id}.py")
        
        if not os.path.exists(agent_solution_path):
            continue
            
        # Load generator and reference
        gen_mod = load_module_from_path(f"{prob_id}_gen", os.path.join(prob['dir'], "generator.py"))
        ref_mod = load_module_from_path(f"{prob_id}_ref", os.path.join(prob['dir'], "reference.py"))
        
        # Load agent solution
        agent_mod = load_module_from_path(f"{prob_id}_{agent}", agent_solution_path)
        
        tests = gen_mod.generate_tests(100) # generate 100 test cases
        
        ref_results = run_tests_concurrently(ref_mod.solve, tests)
        agent_results = run_tests_concurrently(agent_mod.solve, tests)
        
        # 1. Correctness (50%)
        corr_score = evaluate_correctness(ref_results, agent_results)
        
        # 2. Optimality (25%)
        with open(agent_solution_path, 'r') as f:
            agent_code = f.read()
        opt_score = evaluate_optimality(agent_code, prob.get('optimal_time', 'O(n)'), prob.get('optimal_space', 'O(1)'))
        
        # 3. Runtime (10%)
        run_score = evaluate_runtime(ref_results, agent_results)
        
        # 4. Quality (15%)
        qual_score = evaluate_quality(agent_solution_path)
        
        agent_total_corr += corr_score
        agent_total_opt += opt_score
        agent_total_run += run_score
        agent_total_qual += qual_score
        
    avg_corr = agent_total_corr / num_problems
    avg_opt = agent_total_opt / num_problems
    avg_run = agent_total_run / num_problems
    avg_qual = agent_total_qual / num_problems
    
    final_score = (0.50 * avg_corr) + (0.25 * avg_opt) + (0.10 * avg_run) + (0.15 * avg_qual)
    
    return agent, {
        'Correctness': avg_corr,
        'Optimality': avg_opt,
        'Runtime': avg_run,
        'Quality': avg_qual,
        'Final': final_score
    }

def main():
    problems_data = load_problem_metadata()
    agents = get_agents()
    
    agent_scores = {}
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(agents) if agents else 1) as executor:
        future_to_agent = {executor.submit(evaluate_agent, agent, problems_data): agent for agent in agents}
        
        for future in concurrent.futures.as_completed(future_to_agent):
            agent = future_to_agent[future]
            try:
                agent_name, scores = future.result()
                agent_scores[agent_name] = scores
            except Exception as exc:
                print(f'{agent} generated an exception: {exc}')
                
    print_leaderboard(agent_scores)

if __name__ == "__main__":
    main()
