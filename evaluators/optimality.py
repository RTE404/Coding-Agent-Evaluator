import os
import google.generativeai as genai

# Setup API Key
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

def evaluate_optimality(agent_code, optimal_time, optimal_space):
    """
    Use Gemini LLM to estimate the time and space complexity of the code
    and compare it against the optimal values.
    Returns a score 0-100.
    """
    if not os.environ.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY") == "your_api_key_here":
        return 0.0 # Return 0 if API is not configured properly to fail safely during MVP test

    try:
        model = genai.GenerativeModel('gemini-3.5-flash')
        prompt = f"""
        Analyze the following Python solution.
        Target optimal time complexity: {optimal_time}
        Target optimal space complexity: {optimal_space}
        
        Code:
        ```python
        {agent_code}
        ```
        
        Estimate the time and space complexity of this code.
        If it perfectly matches both targets, return 100.
        If it is slightly worse (e.g., O(n log n) instead of O(n)), return 70.
        If it is significantly worse (e.g., O(n^2) instead of O(n)), return 40.
        If it is extremely inefficient, return 0.
        
        Output ONLY a number between 0 and 100 representing the optimality score.
        """
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Try extracting a number
        import re
        match = re.search(r'\d+', text)
        if match:
            return float(match.group())
        return 50.0 # Fallback
    except Exception as e:
        print(f"LLM Eval Error (Optimality): {e}")
        return 0.0
