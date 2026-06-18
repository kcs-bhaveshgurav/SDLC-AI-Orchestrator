from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.core.config import settings


@dataclass
class AIResponse:
    content: str
    tokens_used: int | None = None
    model: str | None = None
    provider: str | None = None


class AIProvider(ABC):
    @abstractmethod
    async def generate(self, system_prompt: str, user_prompt: str, model: str | None = None) -> AIResponse:
        pass


class OpenAIProvider(AIProvider):
    async def generate(self, system_prompt: str, user_prompt: str, model: str | None = None) -> AIResponse:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        model_name = model or settings.DEFAULT_AI_MODEL
        response = await client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        content = response.choices[0].message.content or ""
        tokens = response.usage.total_tokens if response.usage else None
        return AIResponse(content=content, tokens_used=tokens, model=model_name, provider="openai")


class AnthropicProvider(AIProvider):
    async def generate(self, system_prompt: str, user_prompt: str, model: str | None = None) -> AIResponse:
        from anthropic import AsyncAnthropic

        client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        model_name = model or "claude-3-5-sonnet-20241022"
        response = await client.messages.create(
            model=model_name,
            max_tokens=8192,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=0.3,
        )
        content = response.content[0].text if response.content else ""
        tokens = (response.usage.input_tokens + response.usage.output_tokens) if response.usage else None
        return AIResponse(content=content, tokens_used=tokens, model=model_name, provider="anthropic")


class GeminiProvider(AIProvider):
    async def generate(self, system_prompt: str, user_prompt: str, model: str | None = None) -> AIResponse:
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model_name = model or "gemini-1.5-pro"
        gemini_model = genai.GenerativeModel(model_name, system_instruction=system_prompt)
        response = await gemini_model.generate_content_async(user_prompt)
        content = response.text or ""
        return AIResponse(content=content, model=model_name, provider="gemini")


def get_ai_provider(provider_name: str | None = None) -> AIProvider:
    name = (provider_name or settings.DEFAULT_AI_PROVIDER).lower()
    providers: dict[str, AIProvider] = {
        "openai": OpenAIProvider(),
        "anthropic": AnthropicProvider(),
        "gemini": GeminiProvider(),
    }
    if name not in providers:
        raise ValueError(f"Unsupported AI provider: {name}")
    return providers[name]
