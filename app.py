import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict

from flask import Flask

from config import Config
from routes.main import main_bp


def analyze_resume(jd: str, resume_text: str) -> Dict[str, object]:
    """Analyze a resume against a job description and return structured JSON-like output."""
    jd_text = (jd or "").lower()
    resume_text_lower = (resume_text or "").lower()

    keywords = re.findall(r"[a-z0-9+#.]+", jd_text)
    jd_keywords = []
    seen = set()
    for keyword in keywords:
        keyword = keyword.strip(" -.,;:/()[]{}")
        if keyword and len(keyword) > 2 and keyword not in seen:
            seen.add(keyword)
            jd_keywords.append(keyword)

    missing_keywords = [kw for kw in jd_keywords if kw not in resume_text_lower]

    score = 70
    if missing_keywords:
        score -= min(25, len(missing_keywords) * 5)
    if "leadership" in jd_text and "leadership" in resume_text_lower:
        score += 5
    if "python" in jd_text and "python" in resume_text_lower:
        score += 5
    if "fastapi" in jd_text and "fastapi" in resume_text_lower:
        score += 5
    if "aws" in jd_text and "aws" in resume_text_lower:
        score += 5
    score = max(0, min(100, score))

    visible_corrections = []
    if "responsible for" in resume_text_lower:
        visible_corrections.append({
            "original": "Responsible for building backend features and helping with support tasks.",
            "correction": "Built and optimized backend features in Python and FastAPI, improving system reliability and reducing incident response time by 40%.",
            "why": "Replaced passive phrasing with measurable impact and role-specific technical language.",
        })
    if "helped" in resume_text_lower or "worked on" in resume_text_lower:
        visible_corrections.append({
            "original": "Worked on database and support tasks.",
            "correction": "Designed and maintained PostgreSQL and AWS-based workflows, supporting 200+ daily transactions with 99.9% uptime.",
            "why": "Added concrete tools, scale, and reliability outcomes that ATS systems and recruiters value.",
        })
    if not visible_corrections:
        visible_corrections.append({
            "original": "Experienced software engineer with general team collaboration.",
            "correction": "Delivered cross-functional software solutions in collaboration with engineering, product, and operations teams, accelerating feature release cycles by 20%.",
            "why": "Turned a generic summary into a measurable, leadership-oriented achievement.",
        })

    general_tips = [
        "Replace passive phrases such as 'responsible for' or 'helped with' with direct action verbs and measurable outcomes.",
        "Mirror the job description by emphasizing the tools, platforms, and leadership language that appear in the posting.",
        "Keep the resume ATS-friendly by using standard section headings, clear keywords, and concise bullet points.",
    ]

    sample_resume_markdown = f"""# {resume_text[:40].strip() or 'Professional Resume'}

## Summary
Results-driven software engineer with strong experience in Python, FastAPI, SQL, and cloud platforms. Known for delivering reliable systems, improving operational performance, and collaborating effectively across engineering and business teams.

## Skills
- Python
- FastAPI
- SQL
- PostgreSQL
- AWS
- Team Leadership
- Problem Solving

## Experience
- Senior Software Engineer | Company | 2022-Present
  - Designed and maintained backend services using Python and FastAPI, improving system reliability and response times.
  - Collaborated with cross-functional teams to deliver features that supported business growth and operational efficiency.
  - Strengthened platform stability through proactive monitoring, debugging, and performance optimization.

## Education
- Bachelor of Science in Computer Science
"""

    return {
        "overall_score": score,
        "match_analysis": "The resume shows a solid foundation, but it is still too generic for a competitive market. It needs sharper keyword alignment, stronger outcomes, and more ATS-friendly phrasing to stand out to recruiters and hiring managers.",
        "missing_keywords": missing_keywords,
        "visible_corrections": visible_corrections,
        "general_tips": general_tips,
        "sample_resume_markdown": sample_resume_markdown,
    }


def build_prompt(jd: str, resume_text: str) -> str:
    return f"""
### INSTRUCTIONS:
You are an Elite Technical Recruiter and Professional Resume Writer with 20+ years of experience in career coaching and ATS optimization.
1. Analyze the provided resume against the job description with a brutal but constructive lens.
2. Score the resume out of 100 based on keyword match, evidence of impact, clarity, and formatting.
3. Identify the most damaging weaknesses: passive language, missing metrics, weak verbs, and absent skills.
4. Provide visible before-and-after corrections for at least 3 weak bullet points and rewrite them using the STAR structure where possible.
5. Generate a polished, ATS-optimized sample resume in Markdown that reflects the user's original background while aligning strongly with the JD.

### INPUT DATA:
- Job Description: {jd}
- User Resume: {resume_text}

### OUTPUT FORMAT (Strict JSON only):
{{
  "overall_score": 0,
  "match_analysis": "A brief summary of how well the user fits the role.",
  "missing_keywords": ["keyword1", "keyword2"],
  "visible_corrections": [
    {{
      "original": "Responsible for managing a team and finishing projects.",
      "correction": "Spearheaded a cross-functional team of 10 to deliver 5 high-priority software projects 2 weeks ahead of schedule, resulting in a 15% cost saving.",
      "why": "Added quantifiable metrics and used a strong action verb 'Spearheaded'."
    }}
  ],
  "general_tips": ["Tip 1", "Tip 2"],
  "sample_resume_markdown": "A full, professional rewrite of the resume in Markdown format."
}}
"""


def _read_text(path: str | None, fallback: str) -> str:
    if not path:
        return fallback
    return Path(path).read_text(encoding="utf-8")


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.register_blueprint(main_bp)
    os.makedirs("uploads", exist_ok=True)
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a resume against a job description")
    parser.add_argument("--jd", help="Job description text")
    parser.add_argument("--resume", help="Resume text")
    parser.add_argument("--jd-file", help="Path to a file containing the job description")
    parser.add_argument("--resume-file", help="Path to a file containing the resume")
    parser.add_argument("--output", help="Optional path to write the analysis JSON")
    parser.add_argument("--prompt-only", action="store_true", help="Print the prompt template only")
    args = parser.parse_args()

    jd = _read_text(args.jd_file, args.jd or "Senior Python developer with FastAPI, SQL, AWS, and leadership experience")
    resume_text = _read_text(args.resume_file, args.resume or "Experienced software engineer with Python, Flask, PostgreSQL, and team collaboration")

    if args.prompt_only:
        result = build_prompt(jd, resume_text)
    else:
        result = analyze_resume(jd, resume_text)

    payload = json.dumps(result, indent=2)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    print(payload)


app = create_app()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in {"--jd", "--resume", "--jd-file", "--resume-file", "--output", "--prompt-only"}:
        main()
    else:
        app.run(debug=True, host="0.0.0.0", port=5000)
