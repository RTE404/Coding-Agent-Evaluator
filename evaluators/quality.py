import os
import subprocess
from radon.complexity import cc_visit
import google.generativeai as genai

def evaluate_quality(agent_code_path):
    """
    Computes a code quality score (0-100) combining:
    - Cyclomatic complexity (Radon)
    - Linting (Ruff)
    - LLM Qualitative Review
    """
    with open(agent_code_path, 'r') as f:
        code = f.read()
        
    score = 100.0
    
    # 1. Radon Cyclomatic Complexity
    try:
        blocks = cc_visit(code)
        # Average complexity of functions
        if blocks:
            avg_cc = sum(b.complexity for b in blocks) / len(blocks)
            # Penalize if average CC > 5
            if avg_cc > 5:
                score -= min(30, (avg_cc - 5) * 5)
    except Exception as e:
        pass
        
    # 2. Ruff Linting
    try:
        result = subprocess.run(
            ['ruff', 'check', agent_code_path],
            capture_output=True,
            text=True
        )
        # Simple heuristic: 2 points off per lint error, up to 30 points
        lint_errors = result.stdout.count('\n')
        score -= min(30, lint_errors * 2)
    except Exception as e:
        pass
        
    # 3. LLM Qualitative (Readability, Simplicity)
    if os.environ.get("GEMINI_API_KEY") and os.environ.get("GEMINI_API_KEY") != "your_api_key_here":
        try:
            model = genai.GenerativeModel('gemini-3.5-flash')
            prompt = f"""
            Analyze the following Python code for readability, naming quality, and simplicity.
            Code:
            ```python
            {code}
            ```
            Output ONLY a number between 0 and 40 representing the qualitative score.
            40 means perfect, elegant code.
            20 means average, typical competitive programming code.
            0 means unreadable garbage.
            """
            response = model.generate_content(prompt)
            import re
            match = re.search(r'\d+', response.text)
            if match:
                qual_score = float(match.group())
                # Replace a 40 point chunk of the score with the LLM's assessment
                score = (score * 0.6) + min(40, qual_score)
        except Exception:
            pass

    return max(0.0, min(100.0, score))
