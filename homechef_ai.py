"""Server-side AI and Hindsight memory integration for AI HomeChef India.

API keys stay on the backend. Hindsight memory is opt-in per browser/profile.
"""
from __future__ import annotations

import logging
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=False)
logger = logging.getLogger(__name__)


class AssistantConfigurationError(RuntimeError):
    """Raised when the language-model service is not configured."""


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _safe_slug(value: str, fallback: str = "default") -> str:
    value = re.sub(r"[^a-z0-9-]+", "-", (value or "").lower()).strip("-")
    return (value[:48] or fallback)


def bank_id_for_user(user_id: str | None = None) -> str:
    """Use the exact existing Hindsight bank selected in server configuration.

    This deployment intentionally targets the owner's existing shared bank. For a
    public multi-user deployment, introduce authenticated per-user bank isolation.
    """
    bank_id = os.getenv("HINDSIGHT_BANK_ID", "ai home chef india").strip()
    if not bank_id:
        raise AssistantConfigurationError("HINDSIGHT_BANK_ID is empty.")
    return bank_id


@lru_cache(maxsize=1)
def _openai_client():
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise AssistantConfigurationError(
            "OPENAI_API_KEY is missing. Add your OpenAI API key to the server-side .env file."
        )
    try:
        from openai import OpenAI
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise AssistantConfigurationError("Install dependencies with: pip install -r requirements.txt") from exc
    kwargs = {"api_key": api_key, "timeout": float(os.getenv("OPENAI_TIMEOUT_SECONDS", "45"))}
    base_url = os.getenv("OPENAI_BASE_URL", "").strip()
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


@lru_cache(maxsize=1)
def _hindsight_client():
    api_key = os.getenv("HINDSIGHT_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from hindsight_client import Hindsight
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError("Install Hindsight with: pip install hindsight-client") from exc
    return Hindsight(
        base_url=os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai").rstrip("/"),
        api_key=api_key,
        timeout=float(os.getenv("HINDSIGHT_TIMEOUT_SECONDS", "30")),
    )


@lru_cache(maxsize=128)
def _ensure_bank(bank_id: str) -> bool:
    client = _hindsight_client()
    if client is None:
        return False
    try:
        client.create_bank(
            bank_id=bank_id,
            name="AI HomeChef India",
            background=(
                "Cooking assistant memory for a HomeChef user. Remember durable cooking "
                "preferences, cuisine choices, skill level, ingredient preferences and feedback. "
                "Do not infer medical facts or treat food allergy statements as medical advice."
            ),
        )
    except Exception as exc:
        # Existing bank is expected on subsequent requests. A real retain/recall call
        # below will surface authentication or connectivity problems if present.
        logger.debug("Hindsight bank create skipped for %s: %s", bank_id, exc)
    return True


def recall_memories(question: str, user_id: str | None = None, enabled: bool = True) -> list[str]:
    if not enabled:
        return []
    client = _hindsight_client()
    if client is None:
        return []
    bank_id = bank_id_for_user(user_id)
    _ensure_bank(bank_id)
    try:
        result = client.recall(bank_id=bank_id, query=question, budget="low", max_tokens=1800)
        return [str(item.text) for item in (result.results or []) if getattr(item, "text", None)]
    except Exception:
        logger.exception("Hindsight recall failed; continuing without memory")
        return []


def retain_exchange(
    question: str,
    answer: str,
    user_id: str | None = None,
    language: str = "en-IN",
    enabled: bool = True,
) -> bool:
    if not enabled:
        return False
    client = _hindsight_client()
    if client is None:
        return False
    bank_id = bank_id_for_user(user_id)
    _ensure_bank(bank_id)
    content = (
        f"HomeChef conversation ({language}). User asked: {question.strip()}\n"
        f"AI HomeChef answered: {answer.strip()}"
    )
    try:
        client.retain(
            bank_id=bank_id,
            content=content,
            context="AI HomeChef India cooking conversation; user opted into memory.",
            retain_async=True,
        )
        return True
    except Exception:
        logger.exception("Hindsight retain failed; answer was still delivered")
        return False


def find_recipe_context(question: str, recipes: Iterable[dict] | None = None, limit: int = 4) -> str:
    """Simple transparent lexical lookup over the curated local recipe catalogue."""
    if recipes is None:
        import json
        recipe_path = ROOT / "recipes.json"
        try:
            recipes = json.loads(recipe_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return ""
    tokens = {t for t in re.findall(r"[a-zA-Z]{3,}", question.lower())}
    ranked: list[tuple[int, dict]] = []
    for recipe in recipes:
        searchable = " ".join(
            [str(recipe.get("name", "")), str(recipe.get("region", "")),
             str(recipe.get("meal", "")), *map(str, recipe.get("ingredients", []))]
        ).lower()
        score = sum(1 for token in tokens if token in searchable)
        if score:
            ranked.append((score, recipe))
    ranked.sort(key=lambda item: item[0], reverse=True)
    blocks = []
    for _, recipe in ranked[:limit]:
        blocks.append(
            f"{recipe.get('name')} ({recipe.get('region')}; {recipe.get('minutes')} min)\n"
            f"Ingredients: {', '.join(map(str, recipe.get('ingredients', [])))}\n"
            f"Steps: {'; '.join(map(str, recipe.get('steps', [])))}"
        )
    return "\n\n".join(blocks)


def answer_question(
    question: str,
    language: str = "en-IN",
    user_id: str | None = None,
    remember: bool = False,
    recipes: Iterable[dict] | None = None,
) -> dict:
    question = (question or "").strip()
    if not question:
        raise ValueError("Please enter a cooking question.")

    memories = recall_memories(question, user_id=user_id, enabled=remember)
    recipe_context = find_recipe_context(question, recipes=recipes)
    memory_context = "\n".join(f"- {item}" for item in memories) or "No relevant saved memories."
    language_name = {"te-IN": "Telugu", "hi-IN": "Hindi", "en-IN": "English"}.get(language, "English")
    system_prompt = (
        "You are AI HomeChef India, a careful, friendly Indian cooking assistant. "
        "Answer in the requested language. Give practical, ordered steps and realistic quantities. "
        "Use the supplied recipe catalogue when relevant, but do not claim a recipe is in the catalogue if it is not. "
        "Ask a short clarifying question when essential details are missing. Never invent nutrition or medical claims. "
        "For allergies, food poisoning, pregnancy or medical dietary restrictions, advise checking with a qualified professional "
        "and do not guarantee that a dish is safe. Mention cross-contamination when relevant. "
        "Do not claim to see or analyse a cooking video unless video analysis is actually provided. "
        f"Respond in {language_name}."
    )
    user_prompt = (
        f"User cooking question:\n{question}\n\n"
        f"Relevant saved cooking memories (may be incomplete; do not overgeneralize):\n{memory_context}\n\n"
        f"Relevant entries from the local recipe catalogue:\n{recipe_context or 'No close catalogue match found.'}"
    )
    client = _openai_client()
    response = client.chat.completions.create(
        model=os.getenv("HOMECOOK_LLM_MODEL", "gpt-4o-mini"),
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        temperature=0.4,
        max_tokens=750,
    )
    answer = (response.choices[0].message.content or "").strip()
    if not answer:
        raise RuntimeError("The AI model returned an empty response. Please try again.")
    saved = retain_exchange(question, answer, user_id=user_id, language=language, enabled=remember)
    return {
        "answer": answer,
        "memory_enabled": bool(remember),
        "memories_used": len(memories),
        "memory_saved": saved,
    }


def integration_status() -> dict:
    return {
        "openai_configured": bool(os.getenv("OPENAI_API_KEY", "").strip()),
        "hindsight_configured": bool(os.getenv("HINDSIGHT_API_KEY", "").strip()),
        "model": os.getenv("HOMECOOK_LLM_MODEL", "gpt-4o-mini"),
        "hindsight_base_url": os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai"),
    }
