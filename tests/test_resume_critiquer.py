import unittest

from app import analyze_resume, build_prompt


class ResumeCritiquerTests(unittest.TestCase):
    def test_analyze_resume_returns_expected_structure(self):
        jd = "Senior Python developer with FastAPI, SQL, AWS, and leadership experience"
        resume = "Experienced software engineer with Python, Flask, PostgreSQL, and team collaboration"

        result = analyze_resume(jd, resume)

        self.assertIn("overall_score", result)
        self.assertIn("match_analysis", result)
        self.assertIn("missing_keywords", result)
        self.assertIn("visible_corrections", result)
        self.assertIn("general_tips", result)
        self.assertIn("sample_resume_markdown", result)
        self.assertGreaterEqual(result["overall_score"], 0)
        self.assertLessEqual(result["overall_score"], 100)
        self.assertTrue(result["missing_keywords"])

    def test_build_prompt_contains_required_output_fields(self):
        prompt = build_prompt("Senior Python developer", "Software engineer")

        self.assertIn("### INSTRUCTIONS:", prompt)
        self.assertIn("OUTPUT FORMAT (Strict JSON only)", prompt)
        self.assertIn('"overall_score": 0', prompt)
        self.assertIn('"sample_resume_markdown"', prompt)
        self.assertIn("Elite Technical Recruiter", prompt)

    def test_visible_corrections_are_generated_from_resume_language(self):
        result = analyze_resume(
            "Senior Python developer with FastAPI, SQL, AWS, and leadership experience",
            "Responsible for building backend features and helping with support tasks."
        )

        self.assertTrue(result["visible_corrections"])
        self.assertIn("Responsible for", result["visible_corrections"][0]["original"])
        self.assertIn("Python", result["visible_corrections"][0]["correction"])


if __name__ == "__main__":
    unittest.main()
