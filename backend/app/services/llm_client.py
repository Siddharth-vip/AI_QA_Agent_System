from __future__ import annotations

import json
import re
from typing import Any

import httpx

from ..config import settings


def _extract_json_block(raw: str) -> Any:
    text = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    obj_start = text.find("{")
    obj_end = text.rfind("}")
    arr_start = text.find("[")
    arr_end = text.rfind("]")

    candidates: list[str] = []
    if obj_start != -1 and obj_end > obj_start:
        candidates.append(text[obj_start : obj_end + 1])
    if arr_start != -1 and arr_end > arr_start:
        candidates.append(text[arr_start : arr_end + 1])

    for candidate in sorted(candidates, key=len, reverse=True):
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            continue
    raise ValueError(f"Model did not return valid JSON. Response excerpt: {raw[:400]}")


class LLMClient:
    """Real LLM client supporting Ollama, OpenAI, Gemini, and Groq without fabricated fallbacks."""

    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
    ) -> None:
        self.provider = (provider or settings.llm_provider).lower()
        self.model = model or settings.llm_model

    async def check_health(self) -> dict[str, Any]:
        if self.provider == "ollama":
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags")
                    resp.raise_for_status()
                    models = [m.get("name") for m in resp.json().get("models", [])]
                    return {
                        "provider": "ollama",
                        "model": self.model,
                        "reachable": True,
                        "available_models": models,
                    }
            except Exception as exc:
                return {
                    "provider": "ollama",
                    "model": self.model,
                    "reachable": False,
                    "error": str(exc),
                }
        return {
            "provider": self.provider,
            "model": self.model,
            "reachable": bool(
                (self.provider == "openai" and settings.openai_api_key)
                or (self.provider == "gemini" and settings.gemini_api_key)
                or (self.provider == "groq" and settings.groq_api_key)
            ),
        }

    async def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
        temperature: float = 0.15,
    ) -> str:
        if self.provider == "ollama":
            return await self._call_ollama(system_prompt, user_prompt, json_mode, temperature)
        if self.provider == "openai":
            return await self._call_openai_compat(
                "https://api.openai.com/v1/chat/completions",
                settings.openai_api_key,
                system_prompt,
                user_prompt,
                json_mode,
                temperature,
            )
        if self.provider == "groq":
            return await self._call_openai_compat(
                "https://api.groq.com/openai/v1/chat/completions",
                settings.groq_api_key,
                system_prompt,
                user_prompt,
                json_mode,
                temperature,
            )
        if self.provider == "gemini":
            return await self._call_gemini(system_prompt, user_prompt, json_mode, temperature)
        raise ValueError(f"Unsupported LLM_PROVIDER: {self.provider}")

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
    ) -> Any:
        raw = await self.generate_text(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_mode=True,
            temperature=temperature,
        )
        try:
            return _extract_json_block(raw)
        except ValueError:
            repair_prompt = (
                "Convert the following content into strict valid JSON only, with no markdown fences or commentary:\n\n"
                + raw[:6000]
            )
            repaired = await self.generate_text(
                system_prompt="You output strictly valid JSON and nothing else.",
                user_prompt=repair_prompt,
                json_mode=True,
                temperature=0.0,
            )
            return _extract_json_block(repaired)

    async def _call_ollama(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool,
        temperature: float,
    ) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_ctx": 6144,
                "num_predict": 1600,
            },
        }
        if json_mode:
            payload["format"] = "json"

        url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
        chunks: list[str] = []
        timeout = httpx.Timeout(connect=10.0, read=180.0, write=30.0, pool=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("POST", url, json=payload) as resp:
                if resp.status_code >= 400:
                    body = await resp.aread()
                    raise RuntimeError(f"Ollama error ({resp.status_code}): {body.decode('utf-8', 'replace')[:400]}")
                async for line in resp.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    piece = chunk.get("message", {}).get("content", "")
                    if piece:
                        chunks.append(piece)
                    if chunk.get("done"):
                        break

        content = "".join(chunks)
        if not content.strip():
            raise RuntimeError("Ollama returned an empty response.")
        return content

    async def _call_openai_compat(
        self,
        endpoint: str,
        api_key: str,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool,
        temperature: float,
    ) -> str:
        if not api_key:
            raise RuntimeError(f"API key is not configured for provider '{self.provider}'.")
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.post(
                endpoint,
                headers={"Authorization": f"Bearer {api_key}"},
                json=payload,
            )
            if resp.status_code >= 400:
                raise RuntimeError(f"{self.provider} error ({resp.status_code}): {resp.text[:400]}")
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def _call_gemini(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool,
        temperature: float,
    ) -> str:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
            f"?key={settings.gemini_api_key}"
        )
        gen_cfg: dict[str, Any] = {"temperature": temperature}
        if json_mode:
            gen_cfg["responseMimeType"] = "application/json"
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": gen_cfg,
        }
        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.post(endpoint, json=payload)
            if resp.status_code >= 400:
                raise RuntimeError(f"Gemini error ({resp.status_code}): {resp.text[:400]}")
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
