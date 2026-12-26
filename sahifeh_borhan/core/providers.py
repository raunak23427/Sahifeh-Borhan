"""Universal Local & Cloud Multi-Provider LLM Adapter for Sahifeh Borhan.

Supports seamless plug-and-play connection to ANY local or remote LLM API key / endpoint:
  - Local / Air-Gapped: Ollama, LM Studio, vLLM, llama.cpp, LocalAI, Deterministic Offline RAG
  - Cloud & Gateways:   Google Gemini, OpenAI, Anthropic Claude, OpenRouter, DeepSeek, Groq,
                        and ANY custom OpenAI-compatible proxy/gateway (e.g. AvalAI, Liara, GapGPT).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from typing import Any, Dict, Iterator, List, Optional
import requests


@dataclass(frozen=True)
class ProviderPreset:
    id: str
    name: str
    name_fa: str
    locality: str  # "local" | "cloud" | "hybrid"
    protocol: str  # "openai" | "gemini" | "anthropic" | "ollama" | "offline"
    default_base_url: str
    default_model: str
    requires_api_key: bool
    env_key_name: str
    notes: str


PROVIDER_PRESETS: Dict[str, ProviderPreset] = {
    "ollama": ProviderPreset(
        id="ollama",
        name="Ollama (Local)",
        name_fa="Ollama (مدل کاملاً محلی)",
        locality="local",
        protocol="ollama",
        default_base_url="http://localhost:11434",
        default_model="qwen2.5:14b",
        requires_api_key=False,
        env_key_name="OLLAMA_API_KEY",
        notes="Zero-cloud local Persian-capable models (Qwen 2.5, Gemma 3, Aya Expanse, Llama 3.3).",
    ),
    "lmstudio": ProviderPreset(
        id="lmstudio",
        name="LM Studio (Local)",
        name_fa="LM Studio (محلی)",
        locality="local",
        protocol="openai",
        default_base_url="http://localhost:1234/v1",
        default_model="local-model",
        requires_api_key=False,
        env_key_name="LMSTUDIO_API_KEY",
        notes="OpenAI-compatible local desktop server via LM Studio.",
    ),
    "vllm": ProviderPreset(
        id="vllm",
        name="vLLM / llama.cpp (Local GPU)",
        name_fa="vLLM / llama.cpp (سرور محلی)",
        locality="local",
        protocol="openai",
        default_base_url="http://localhost:8000/v1",
        default_model="Qwen/Qwen2.5-14B-Instruct",
        requires_api_key=False,
        env_key_name="VLLM_API_KEY",
        notes="Self-hosted high-throughput local GPU or on-prem institutional inference server.",
    ),
    "gemini": ProviderPreset(
        id="gemini",
        name="Google Gemini",
        name_fa="گوگل جمنای (Gemini)",
        locality="cloud",
        protocol="gemini",
        default_base_url="https://generativelanguage.googleapis.com/v1beta",
        default_model="gemini-2.5-flash",
        requires_api_key=True,
        env_key_name="GEMINI_API_KEY",
        notes="Native Gemini REST API with strong Persian & Classical Arabic comprehension.",
    ),
    "openai": ProviderPreset(
        id="openai",
        name="OpenAI",
        name_fa="OpenAI (GPT-4o / o3)",
        locality="cloud",
        protocol="openai",
        default_base_url="https://api.openai.com/v1",
        default_model="gpt-4o-mini",
        requires_api_key=True,
        env_key_name="OPENAI_API_KEY",
        notes="Official OpenAI Chat Completions API.",
    ),
    "anthropic": ProviderPreset(
        id="anthropic",
        name="Anthropic Claude",
        name_fa="Anthropic Claude",
        locality="cloud",
        protocol="anthropic",
        default_base_url="https://api.anthropic.com/v1",
        default_model="claude-3-7-sonnet-latest",
        requires_api_key=True,
        env_key_name="ANTHROPIC_API_KEY",
        notes="Native Anthropic Messages API with nuanced Persian prose.",
    ),
    "openrouter": ProviderPreset(
        id="openrouter",
        name="OpenRouter (200+ Models)",
        name_fa="OpenRouter (۲۰۰+ مدل)",
        locality="cloud",
        protocol="openai",
        default_base_url="https://openrouter.ai/api/v1",
        default_model="google/gemini-2.5-flash",
        requires_api_key=True,
        env_key_name="OPENROUTER_API_KEY",
        notes="Single key access to Gemini, Claude, GPT, DeepSeek, Qwen & Llama models.",
    ),
    "deepseek": ProviderPreset(
        id="deepseek",
        name="DeepSeek",
        name_fa="DeepSeek",
        locality="cloud",
        protocol="openai",
        default_base_url="https://api.deepseek.com/v1",
        default_model="deepseek-chat",
        requires_api_key=True,
        env_key_name="DEEPSEEK_API_KEY",
        notes="DeepSeek V3 / R1 OpenAI-compatible endpoint.",
    ),
    "groq": ProviderPreset(
        id="groq",
        name="Groq LPU",
        name_fa="Groq (استنتاج فوق‌سریع)",
        locality="cloud",
        protocol="openai",
        default_base_url="https://api.groq.com/openai/v1",
        default_model="llama-3.3-70b-versatile",
        requires_api_key=True,
        env_key_name="GROQ_API_KEY",
        notes="Sub-second LPU inference via OpenAI-compatible API.",
    ),
    "custom": ProviderPreset(
        id="custom",
        name="Custom OpenAI-Compatible Gateway",
        name_fa="درگاه سفارشی (AvalAI / Liara / Proxy)",
        locality="hybrid",
        protocol="openai",
        default_base_url="https://api.avalai.ir/v1",
        default_model="gpt-4o-mini",
        requires_api_key=False,
        env_key_name="SAHIFEH_API_KEY",
        notes="Connect ANY Iranian gateway (AvalAI, Liara, GapGPT, Metis) or private OpenAI-compatible endpoint.",
    ),
    "offline": ProviderPreset(
        id="offline",
        name="Offline Nahj al-Balagha Knowledge Graph",
        name_fa="حالت کاملاً آفلاین (گراف دانش نهج‌البلاغه)",
        locality="local",
        protocol="offline",
        default_base_url="local://sahifeh-knowledge-graph",
        default_model="sahifeh-bm25-council-v2",
        requires_api_key=False,
        env_key_name="",
        notes="100% deterministic local multi-agent retrieval & structured citation synthesis — zero API key needed.",
    ),
}


@dataclass
class ProviderConfig:
    provider: str = "offline"
    api_key: str = ""
    base_url: str = ""
    model: str = ""
    temperature: float = 0.35
    timeout_s: int = 60
    extra_headers: Dict[str, str] = field(default_factory=dict)

    def resolved(self) -> "ProviderConfig":
        pid = (self.provider or "offline").strip().lower()
        preset = PROVIDER_PRESETS.get(pid, PROVIDER_PRESETS["custom"])
        key = self.api_key or os.getenv("SAHIFEH_API_KEY", "") or (
            os.getenv(preset.env_key_name, "") if preset.env_key_name else ""
        )
        base = (self.base_url or os.getenv("SAHIFEH_BASE_URL", "") or preset.default_base_url).rstrip("/")
        model = self.model or os.getenv("SAHIFEH_MODEL", "") or preset.default_model
        return ProviderConfig(
            provider=pid if pid in PROVIDER_PRESETS else "custom",
            api_key=key,
            base_url=base,
            model=model,
            temperature=self.temperature,
            timeout_s=self.timeout_s,
            extra_headers=dict(self.extra_headers),
        )


def resolve_config_from_env() -> ProviderConfig:
    return ProviderConfig(
        provider=os.getenv("SAHIFEH_PROVIDER", "offline"),
        api_key=os.getenv("SAHIFEH_API_KEY", ""),
        base_url=os.getenv("SAHIFEH_BASE_URL", ""),
        model=os.getenv("SAHIFEH_MODEL", ""),
    ).resolved()


def list_provider_presets() -> List[Dict[str, Any]]:
    return [
        {
            "id": p.id,
            "name": p.name,
            "name_fa": p.name_fa,
            "locality": p.locality,
            "protocol": p.protocol,
            "default_base_url": p.default_base_url,
            "default_model": p.default_model,
            "requires_api_key": p.requires_api_key,
            "notes": p.notes,
        }
        for p in PROVIDER_PRESETS.values()
    ]


class UniversalLLMClient:
    """Protocol-agnostic LLM dispatcher connecting Sahifeh Borhan to ANY local or cloud model."""

    def __init__(self, config: ProviderConfig) -> None:
        self.cfg = config.resolved()
        self.preset = PROVIDER_PRESETS.get(self.cfg.provider, PROVIDER_PRESETS["custom"])

    def _validate(self) -> None:
        if self.preset.protocol == "offline":
            raise RuntimeError("Offline protocol is handled deterministically by the Knowledge Council.")

        if self.preset.requires_api_key and not self.cfg.api_key:
            raise ValueError(
                f"Provider '{self.cfg.provider}' requires an API key. "
                f"Supply --api-key, SAHIFEH_API_KEY, or {self.preset.env_key_name}, "
                "or switch to a local provider ('ollama', 'lmstudio', 'vllm', 'offline')."
            )

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        self._validate()
        proto = self.preset.protocol
        if proto == "gemini":
            return self._call_gemini(system_prompt, user_prompt)
        if proto == "anthropic":
            return self._call_anthropic(system_prompt, user_prompt)
        response = self._chat_request(system_prompt, user_prompt, stream=False)
        response.raise_for_status()
        data = response.json()
        if proto == "ollama":
            return data.get("message", {}).get("content", "").strip()
        return data["choices"][0]["message"]["content"].strip()

    def stream_generate(self, system_prompt: str, user_prompt: str) -> Iterator[str]:
        """Yield text as it arrives, preserving whitespace between tokens."""
        proto = self.preset.protocol
        if proto not in ("ollama", "openai"):
            yield self.complete(system_prompt, user_prompt)
            return

        self._validate()
        with self._chat_request(system_prompt, user_prompt, stream=True) as response:
            response.raise_for_status()
            # Small events must reach the caller before the default 512-byte buffer fills.
            for line in response.iter_lines(chunk_size=1):
                if not line:
                    continue
                if proto == "openai":
                    if not line.startswith(b"data:"):
                        continue
                    line = line[5:].strip()
                    if line == b"[DONE]":
                        return
                data = json.loads(line)
                if "error" in data:
                    raise RuntimeError("Provider returned a streaming error")
                if proto == "ollama":
                    text = data.get("message", {}).get("content")
                else:
                    choices = data.get("choices")
                    if not choices:
                        continue
                    text = choices[0].get("delta", {}).get("content")
                if text:
                    yield text
                if proto == "ollama" and data.get("done"):
                    return
        raise RuntimeError("Provider stream ended before completion")

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.cfg.base_url}/models/{self.cfg.model}:generateContent"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": self.cfg.temperature},
        }
        r = requests.post(
            url,
            params={"key": self.cfg.api_key},
            headers={"Content-Type": "application/json", **self.cfg.extra_headers},
            json=payload,
            timeout=self.cfg.timeout_s,
        )
        r.raise_for_status()
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    def _call_anthropic(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.cfg.base_url}/messages"
        headers = {
            "x-api-key": self.cfg.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
            **self.cfg.extra_headers,
        }
        payload = {
            "model": self.cfg.model,
            "max_tokens": 2048,
            "temperature": self.cfg.temperature,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        r = requests.post(url, headers=headers, json=payload, timeout=self.cfg.timeout_s)
        r.raise_for_status()
        data = r.json()
        blocks = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
        return "\n".join(blocks).strip()

    def _chat_request(self, system_prompt: str, user_prompt: str, *, stream: bool) -> requests.Response:
        ollama = self.preset.protocol == "ollama"
        url = self.cfg.base_url + ("/api/chat" if ollama else "/chat/completions")
        headers = {"Content-Type": "application/json", **self.cfg.extra_headers}
        if self.cfg.api_key:
            headers["Authorization"] = f"Bearer {self.cfg.api_key}"
        if self.cfg.provider == "openrouter":
            headers.setdefault("HTTP-Referer", "https://github.com/arshiaseyedjalili/Sahifeh-Borhan")
            headers.setdefault("X-Title", "Sahifeh Borhan — Digital Soul of Nahj al-Balagha")
        payload: Dict[str, Any] = {
            "model": self.cfg.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if ollama:
            payload["options"] = {"temperature": self.cfg.temperature}
        else:
            payload["temperature"] = self.cfg.temperature
        if stream or ollama:
            payload["stream"] = stream
        return requests.post(url, headers=headers, json=payload, timeout=self.cfg.timeout_s, stream=stream)

    def ping(self) -> Dict[str, Any]:
        """Verify live connectivity to any configured local or cloud provider."""
        if self.preset.protocol == "offline":
            return {
                "ok": True,
                "provider": "offline",
                "model": self.cfg.model,
                "detail": "Offline Nahj al-Balagha 7-node Knowledge Graph ready (zero cloud dependency).",
            }
        try:
            reply = self.complete(
                "Respond with a single word: OK",
                "Connection check for Sahifeh Borhan.",
            )
            return {
                "ok": True,
                "provider": self.cfg.provider,
                "model": self.cfg.model,
                "base_url": self.cfg.base_url,
                "sample_reply": reply[:80],
            }
        except Exception as exc:
            return {
                "ok": False,
                "provider": self.cfg.provider,
                "model": self.cfg.model,
                "base_url": self.cfg.base_url,
                "error": str(exc),
            }
