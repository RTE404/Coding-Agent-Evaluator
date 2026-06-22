import os
import json
import importlib.util

def load_problem_metadata(problems_dir="problems"):
    problems = []
    if not os.path.exists(problems_dir):
        return problems
    for prob_name in os.listdir(problems_dir):
        prob_path = os.path.join(problems_dir, prob_name)
        if os.path.isdir(prob_path):
            json_path = os.path.join(prob_path, "problem.json")
            if os.path.exists(json_path):
                with open(json_path, 'r') as f:
                    meta = json.load(f)
                    meta['id'] = prob_name
                    meta['dir'] = prob_path
                    problems.append(meta)
    return problems

def load_module_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def get_agents(agents_dir="agents"):
    agents = []
    if not os.path.exists(agents_dir):
        return agents
    for agent_name in os.listdir(agents_dir):
        agent_path = os.path.join(agents_dir, agent_name)
        if os.path.isdir(agent_path):
            agents.append(agent_name)
    return agents
