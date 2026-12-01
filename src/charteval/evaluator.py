"""Multimodal model evaluator and deterministic answer scorer."""

from __future__ import annotations

import base64
import os
import re
import time
from pathlib import Path

import httpx
import numpy as np

from .schemas import AnswerType, Difficulty, EvalResult, TaskSpec


def parse_answer(raw_text: str, answer_type: AnswerType) -> float | str | bool | None:
    """Extract a normalized answer from a model's raw text response."""
    text = raw_text.strip()
    if not text:
        return None

    if answer_type == AnswerType.BOOLEAN:
        lower = text.lower()
        if re.search(r"\byes\b|\btrue\b", lower):
            return True
        if re.search(r"\bno\b|\bfalse\b", lower):
            return False
        return None

    if answer_type == AnswerType.NUMERIC:
        cleaned = text.replace(",", "")
        matches = re.findall(r"[-+]?\d*\.?\d+", cleaned)
        if not matches:
            return None
        try:
            return float(matches[-1])
        except ValueError:
            return None

    # CATEGORY: take first clean token/line stripped of quotes/punctuation
    first_line = text.splitlines()[0].strip().strip("`'\".,:;!?")
    return first_line


def score_answer(parsed: float | str | bool | None, task: TaskSpec) -> tuple[bool, str | None]:
    """Compare parsed answer against ground_truth using task tolerance rules."""
    if parsed is None:
        return False, "unparseable_response"

    gt = task.ground_truth
    if task.answer_type == AnswerType.BOOLEAN:
        ok = bool(parsed) is bool(gt)
        return ok, None if ok else f"expected {gt}, got {parsed}"

    if task.answer_type == AnswerType.CATEGORY:
        ok = str(parsed).strip().lower() == str(gt).strip().lower()
        return ok, None if ok else f"expected '{gt}', got '{parsed}'"

    # NUMERIC
    try:
        pred_num = float(parsed)
        gt_num = float(gt)
    except (TypeError, ValueError):
        return False, "non_numeric_prediction"

    abs_err = abs(pred_num - gt_num)
    allowed = max(task.tolerance, abs(gt_num) * task.rel_tolerance)
    ok = abs_err <= allowed
    return ok, None if ok else f"expected {gt_num} (±{allowed:.2f}), got {pred_num}"


def _encode_image_b64(image_path: str) -> str:
    return base64.b64encode(Path(image_path).read_bytes()).decode("ascii")


def _call_mock_model(task: TaskSpec) -> str:
    """Offline baseline simulator (simulates realistic difficulty-dependent errors)."""
    rng = np.random.default_rng(task.seed + 999)
    fail_prob = {Difficulty.EASY: 0.10, Difficulty.MEDIUM: 0.35, Difficulty.HARD: 0.65}[task.difficulty]
    if rng.random() < fail_prob:
        if task.answer_type == AnswerType.BOOLEAN:
            return "No" if task.ground_truth else "Yes"
        if task.answer_type == AnswerType.CATEGORY:
            return "T1" if task.ground_truth != "T1" else "T2"
        return str(round(float(task.ground_truth) * 1.65 + 12.0, 1))

    if task.answer_type == AnswerType.BOOLEAN:
        return "Yes" if task.ground_truth else "No"
    return str(task.ground_truth)


def _call_gemini(task: TaskSpec, model: str, api_key: str) -> str:
    b64 = _encode_image_b64(task.image_path)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": task.question},
                    {"inline_data": {"mime_type": "image/png", "data": b64}},
                ]
            }
        ],
        "generationConfig": {"temperature": 0.0, "maxOutputTokens": 64},
    }
    resp = httpx.post(url, json=payload, timeout=45.0)
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _call_openai_compatible(
    task: TaskSpec,
    model: str,
    api_key: str,
    url: str,
    extra_headers: dict[str, str] | None = None,
) -> str:
    b64 = _encode_image_b64(task.image_path)
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    if extra_headers:
        headers.update(extra_headers)
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 64,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": task.question},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                ],
            }
        ],
    }
    for attempt in range(5):
        resp = httpx.post(url, headers=headers, json=payload, timeout=60.0)
        if resp.status_code in {429, 502, 503, 504} and attempt < 4:
            wait = 5.0 * (attempt + 1) if resp.status_code == 429 else 2.0 * (attempt + 1)
            time.sleep(wait)
            continue
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    raise RuntimeError("Exceeded retry attempts for OpenAI-compatible API.")


def _call_openai(task: TaskSpec, model: str, api_key: str) -> str:
    return _call_openai_compatible(
        task, model, api_key, "https://api.openai.com/v1/chat/completions"
    )


def _call_openrouter(task: TaskSpec, model: str, api_key: str) -> str:
    return _call_openai_compatible(
        task,
        model,
        api_key,
        "https://openrouter.ai/api/v1/chat/completions",
        extra_headers={"X-Title": "ChartEval-Synth"},
    )


def _call_agnes(task: TaskSpec, model: str, api_key: str) -> str:
    time.sleep(1.5)
    return _call_openai_compatible(
        task,
        model,
        api_key,
        "https://apihub.agnes-ai.com/v1/chat/completions",
    )


def _call_anthropic(task: TaskSpec, model: str, api_key: str) -> str:
    b64 = _encode_image_b64(task.image_path)
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": model,
        "max_tokens": 64,
        "temperature": 0.0,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {"type": "base64", "media_type": "image/png", "data": b64},
                    },
                    {"type": "text", "text": task.question},
                ],
            }
        ],
    }
    resp = httpx.post(url, headers=headers, json=payload, timeout=45.0)
    resp.raise_for_status()
    return resp.json()["content"][0]["text"]


def evaluate_task(
    task: TaskSpec,
    provider: str = "mock",
    model: str | None = None,
) -> EvalResult:
    """Run one model on one TaskSpec and return a scored EvalResult."""
    t0 = time.perf_counter()
    prov = provider.lower()
    if prov == "mock":
        model_name = model or "mock-vlm-baseline"
        raw = _call_mock_model(task)
    elif prov == "gemini":
        model_name = model or "gemini-2.5-flash"
        key = os.environ.get("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError("GEMINI_API_KEY environment variable is not set.")
        raw = _call_gemini(task, model_name, key)
    elif prov == "openai":
        model_name = model or "gpt-4o-mini"
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
        raw = _call_openai(task, model_name, key)
    elif prov == "openrouter":
        model_name = model or "google/gemini-2.5-flash"
        key = os.environ.get("OPENROUTER_API_KEY", "")
        if not key:
            raise RuntimeError("OPENROUTER_API_KEY environment variable is not set.")
        raw = _call_openrouter(task, model_name, key)
    elif prov == "agnes":
        model_name = model or "agnes-3.0-flash"
        key = os.environ.get("AGNES_API_KEY", "")
        if not key:
            raise RuntimeError("AGNES_API_KEY environment variable is not set.")
        raw = _call_agnes(task, model_name, key)
    elif prov == "anthropic":
        model_name = model or "claude-3-5-sonnet-latest"
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY environment variable is not set.")
        raw = _call_anthropic(task, model_name, key)
    else:
        raise ValueError(f"Unknown provider: {provider}")

    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    parsed = parse_answer(raw, task.answer_type)
    is_correct, err_reason = score_answer(parsed, task)
    return EvalResult(
        task_id=task.task_id,
        family=task.family,
        difficulty=task.difficulty,
        model_name=model_name,
        raw_response=raw,
        parsed_answer=parsed,
        ground_truth=task.ground_truth,
        is_correct=is_correct,
        error_reason=err_reason,
        latency_ms=latency_ms,
    )
