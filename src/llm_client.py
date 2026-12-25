import asyncio
import os
from typing import Dict, List

import httpx


class LLMConfig:
    VENDOR: str = os.getenv("LLM_VENDOR", "ollama").lower()
    MODEL: str = os.getenv("LLM_MODEL", "qwen2.5:7b")
    API_KEY: str = os.getenv("LLM_API_KEY", "")
    OLLAMA_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


class UnifiedLLMClient:
    """Routes chat completions to OpenAI, Anthropic, Gemini, or local Ollama."""

    def __init__(self, semaphore: asyncio.Semaphore, timeout_s: float = 30.0):
        self.semaphore = semaphore
        self.timeout = httpx.Timeout(timeout_s)

    async def chat(self, messages: List[Dict[str, str]]) -> str:
        async with self.semaphore:
            if LLMConfig.VENDOR == "openai":
                return await self._openai(messages)
            if LLMConfig.VENDOR == "anthropic":
                return await self._anthropic(messages)
            if LLMConfig.VENDOR == "gemini":
                return await self._gemini(messages)
            if LLMConfig.VENDOR == "ollama":
                return await self._ollama(messages)
            raise ValueError(f"Unsupported LLM_VENDOR: {LLMConfig.VENDOR}")

    async def _openai(self, messages: List[Dict[str, str]]) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {LLMConfig.API_KEY}"},
                json={
                    "model": LLMConfig.MODEL,
                    "response_format": {"type": "json_object"},
                    "messages": messages,
                },
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]

    async def _anthropic(self, messages: List[Dict[str, str]]) -> str:
        sys_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
        chat_msgs = [m for m in messages if m["role"] != "system"]
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": LLMConfig.API_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": LLMConfig.MODEL,
                    "max_tokens": 1024,
                    "system": sys_msg,
                    "messages": chat_msgs,
                },
            )
            r.raise_for_status()
            return r.json()["content"][0]["text"]

    async def _gemini(self, messages: List[Dict[str, str]]) -> str:
        sys_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
        contents = [
            {
                "role": "model" if m["role"] == "assistant" else "user",
                "parts": [{"text": m["content"]}],
            }
            for m in messages
            if m["role"] != "system"
        ]
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{LLMConfig.MODEL}:generateContent?key={LLMConfig.API_KEY}"
        )
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.post(
                url,
                json={
                    "systemInstruction": {"parts": [{"text": sys_msg}]},
                    "contents": contents,
                    "generationConfig": {"responseMimeType": "application/json"},
                },
            )
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]

    async def _ollama(self, messages: List[Dict[str, str]]) -> str:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.post(
                f"{LLMConfig.OLLAMA_URL}/api/chat",
                json={
                    "model": LLMConfig.MODEL,
                    "format": "json",
                    "stream": False,
                    "messages": messages,
                },
            )
            r.raise_for_status()
            return r.json()["message"]["content"]
