import json
import os
from typing import Dict, Any

import requests

from config import Config


class AIService:
    def __init__(self):
        self.config = Config

    def _build_system_prompt(self) -> str:
        return """
You are an elite technical recruiter and professional resume writer with 20+ years of experience reviewing software engineering candidates.
Review resumes with a sharp, constructive, and practical lens. Focus on ATS compatibility, technical credibility, evidence of impact, and clarity.
Return valid JSON only.
Structure your response as:
{
  "overall_score": 0,
  "category_scores": {
    "technical_skills": 0,
    "formatting": 0,
    "ats_compatibility": 0,
    "professional_experience": 0,
    "projects": 0,
    "communication": 0
  },
  "strengths": [""],
  "weaknesses": [""],
  "recommendations": [""],
  "ats_score": 0,
  "ats_explanation": "",
  "grammar_review": [{"original": "", "correction": ""}],
  "improved_summary": "",
  "suggested_skills": [""],
  "extracted_text_preview": ""
}
Be honest, specific, and actionable. Prefer concrete examples and concrete improvement steps over generic advice.
"""

    def analyze_resume(self, resume_text: str) -> Dict[str, Any]:
        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text is empty.")

        if self.config.AI_PROVIDER.lower() == "ollama":
            return self._analyze_with_ollama(resume_text)
        return self._analyze_with_groq(resume_text)

    def _analyze_with_groq(self, resume_text: str) -> Dict[str, Any]:
        if not self.config.GROQ_API_KEY:
            raise RuntimeError("Groq API key is not configured.")

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.GROQ_MODEL,
            "messages": [
                {"role": "system", "content": self._build_system_prompt()},
                {"role": "user", "content": resume_text[:8000]},
            ],
            "temperature": 0.3,
        }

        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return self._parse_json(content)

    def _analyze_with_ollama(self, resume_text: str) -> Dict[str, Any]:
        url = f"{self.config.OLLAMA_BASE_URL}/api/generate"
        payload = {
            "model": self.config.OLLAMA_MODEL,
            "prompt": f"{self._build_system_prompt()}\n\nRESUME:\n{resume_text[:8000]}",
            "stream": False,
        }
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return self._parse_json(data.get("response", "{}"))

    def _parse_json(self, content: str) -> Dict[str, Any]:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            start = content.find("{")
            end = content.rfind("}")
            if start != -1 and end != -1 and end > start:
                return json.loads(content[start:end + 1])
            raise ValueError("The AI model returned malformed JSON.")
