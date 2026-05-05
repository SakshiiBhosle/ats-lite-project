import os
import json
import re


def _get_client():
    try:
        from anthropic import Anthropic
        api_key = os.environ.get('ANTHROPIC_API_KEY', '')
        if not api_key:
            return None
        return Anthropic(api_key=api_key)
    except ImportError:
        return None


def generate_candidate_summary(candidate_name, candidate_skills, job_title, required_skills, score):
    client = _get_client()
    matched = {s.lower() for s in candidate_skills} & {s.lower() for s in required_skills}
    missing = {s.lower() for s in required_skills} - {s.lower() for s in candidate_skills}
    strength = "strong" if score >= 75 else "moderate" if score >= 50 else "weak"

    if not client:
        parts = [
            f"{candidate_name} is a {strength} match for the {job_title} role with a {score}% skill score.",
            f"Matched skills: {', '.join(sorted(matched)) if matched else 'none'}.",
        ]
        if missing:
            parts.append(f"Missing: {', '.join(sorted(missing))}.")
        return " ".join(parts)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        messages=[{
            "role": "user",
            "content": (
                f"Write a 2-3 sentence professional ATS candidate assessment.\n\n"
                f"Job: {job_title}\n"
                f"Required Skills: {', '.join(required_skills)}\n"
                f"Candidate: {candidate_name}\n"
                f"Candidate Skills: {', '.join(candidate_skills)}\n"
                f"Match Score: {score}%\n"
                f"Matched: {', '.join(matched) or 'none'}\n"
                f"Missing: {', '.join(missing) or 'none'}\n\n"
                "Be concise and professional. Mention key strengths and skill gaps if any."
            ),
        }],
    )
    return message.content[0].text.strip()


def extract_skills_from_resume(resume_text, required_skills=None):
    client = _get_client()
    if not client:
        return []

    hint = f"\nThe job requires: {', '.join(required_skills)}." if required_skills else ""
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        messages=[{
            "role": "user",
            "content": (
                f"Extract technical and professional skills from this resume text.{hint}\n"
                "Return ONLY a JSON array of skill strings, nothing else.\n\n"
                f"Resume:\n{resume_text[:3000]}\n\n"
                'Format: ["Python", "Django", ...]'
            ),
        }],
    )
    text = message.content[0].text.strip()
    match = re.search(r'\[.*?\]', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return []


def extract_resume_text(file_path):
    try:
        from pypdf import PdfReader
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return ""
