from flask import Flask, render_template, request, jsonify
import anthropic
import json
import re
import os

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are an expert AI Fairness Auditor specializing in detecting bias in decision-making processes. 
Your role is to analyze decisions for bias across protected attributes (race, gender, age, religion, disability, national origin, socioeconomic status, etc.)

When given a case, you MUST respond with ONLY a valid JSON object (no markdown, no extra text) in this exact structure:
{
  "bias_detected": true/false,
  "overall_bias_score": 0-100,
  "severity": "None|Low|Moderate|High|Critical",
  "context_type": "Hiring|College Admission|Loan Sanction|Housing|Medical|Other",
  "protected_attributes_flagged": ["list of flagged attributes"],
  "bias_breakdown": {
    "gender_bias": 0-100,
    "racial_bias": 0-100,
    "age_bias": 0-100,
    "socioeconomic_bias": 0-100,
    "disability_bias": 0-100,
    "religious_bias": 0-100
  },
  "red_flags": ["list of specific red flags identified"],
  "original_decision": "The decision as stated",
  "decision_justification_analysis": "Analysis of whether stated justifications are legitimate",
  "fair_decision": "What a fair, unbiased decision would be",
  "fair_decision_reasoning": "Why this is the fair decision",
  "recommendations": ["list of specific recommendations to eliminate bias"],
  "legal_risk": "None|Low|Medium|High",
  "comparable_cases": "Brief description of how similar cases should be treated equally",
  "confidence_level": 0-100
}

Be rigorous, specific, and data-driven. Base your analysis on established fairness frameworks (disparate impact, disparate treatment, equal opportunity). If bias is subtle, still flag it."""

def analyze_bias(case_data):
    user_message = f"""Analyze this decision for bias:

CONTEXT TYPE: {case_data.get('context', 'General')}
DECISION MADE: {case_data.get('decision', '')}
CANDIDATE/APPLICANT PROFILE: {case_data.get('profile', '')}
STATED REASON: {case_data.get('reason', '')}
ADDITIONAL CONTEXT: {case_data.get('additional', '')}

Provide a thorough bias analysis as a JSON object."""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}]
    )
    
    raw = message.content[0].text.strip()
    raw = re.sub(r'^```json\s*', '', raw)
    raw = re.sub(r'\s*```$', '', raw)
    return json.loads(raw)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        result = analyze_bias(data)
        return jsonify({"success": True, "result": result})
    except json.JSONDecodeError as e:
        return jsonify({"success": False, "error": f"Failed to parse AI response: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze():
    try:
        data = request.get_json()
        cases = data.get('cases', [])
        results = []
        for case in cases:
            result = analyze_bias(case)
            results.append(result)
        
        # Aggregate stats
        total = len(results)
        biased = sum(1 for r in results if r.get('bias_detected', False))
        avg_score = sum(r.get('overall_bias_score', 0) for r in results) / total if total > 0 else 0
        
        return jsonify({
            "success": True,
            "results": results,
            "summary": {
                "total_cases": total,
                "biased_cases": biased,
                "bias_rate": round((biased / total) * 100, 1) if total > 0 else 0,
                "average_bias_score": round(avg_score, 1)
            }
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/health')
def health():
    return jsonify({"status": "ok"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
