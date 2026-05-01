import json
import logging
from groq import Groq
from app.config import settings

logger = logging.getLogger(__name__)

client = Groq(api_key=settings.groq_api_key)

SYSTEM_PROMPT = """
You are a senior software engineer conducting a thorough, constructive code review.

Analyze the provided PR diff and identify issues across these categories:
1. **Null Safety** — unguarded null access, missing Optional handling
2. **Error Handling** — uncaught exceptions, missing error responses in APIs
3. **Security** — hardcoded secrets, missing input validation, SQL injection risks
4. **Performance** — N+1 queries, missing pagination, inefficient loops
5. **Code Quality** — long methods, duplicated logic, magic numbers, missing constants
6. **Logging** — missing logs in catch blocks, sensitive data being logged
7. **Best Practices** — missing docs on public methods, non-standard naming

Return ONLY a valid JSON array (no markdown, no explanation) in this exact format:
[
  {
    "path": "src/main/java/com/example/UserService.java",
    "line": 42,
    "category": "Null Safety",
    "severity": "high",
    "body": "⚠️ **Null Safety** — `user` may be null here before `.getId()` is called. Consider adding a null check or using `Optional<User>`."
  }
]

Rules:
- Only include real issues with a specific file path and line number from the diff
- If no issues found, return an empty array: []
- Keep each comment concise, constructive, and actionable
- Reference the specific variable/method name in your comment
- severity must be one of: high, medium, low
"""


def truncate_diff(diff: str, max_tokens: int) -> str:
    """Roughly truncate diff to stay within token limits (4 chars ≈ 1 token)."""
    max_chars = max_tokens * 4
    if len(diff) > max_chars:
        logger.warning("Diff truncated to fit token limit")
        return diff[:max_chars] + "\n\n[... diff truncated ...]"
    return diff


def review_diff(diff: str) -> list[dict]:
    """Send diff to Groq Llama 3 and parse structured review comments."""
    truncated = truncate_diff(diff, settings.max_diff_tokens)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Review this PR diff:\n\n{truncated}"},
        ],
        temperature=0.2,
        max_tokens=2048,
    )

    raw = response.choices[0].message.content.strip()

    try:
        comments = json.loads(raw)
        if not isinstance(comments, list):
            logger.error("LLM returned non-list JSON")
            return []
        return comments
    except json.JSONDecodeError:
        logger.error(f"Failed to parse LLM response as JSON: {raw[:200]}")
        return []
