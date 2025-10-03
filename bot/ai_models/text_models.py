from typing import Dict, Any
import aiohttp
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
import google.generativeai as genai
from .base_model import AIModel

class GPTModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "gpt-4"):
        super().__init__(api_key, model_name)
        self.client = AsyncOpenAI(api_key=api_key)
        self.model_type = "text"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=kwargs.get("max_tokens", 4000)
            )

            return {
                "success": True,
                "response": response.choices[0].message.content,
                "tokens_used": response.usage.total_tokens,
                "model": self.model_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        descriptions = {
            "gpt-4o": "Самая мощная модель GPT-4, отлично справляется со сложными задачами",
            "gpt-4o-mini": "Быстрая и экономичная версия GPT-4 для повседневных задач",
            "gpt-5": "Новейшая модель от OpenAI с улучшенными способностями",
            "gpt-5-mini": "Компактная версия GPT-5 с балансом скорости и качества"
        }
        return descriptions.get(self.model_name, "Продвинутая языковая модель от OpenAI")


class ClaudeModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(api_key, model_name)
        self.client = AsyncAnthropic(api_key=api_key)
        self.model_type = "text"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            response = await self.client.messages.create(
                model=self.model_name,
                max_tokens=kwargs.get("max_tokens", 4000),
                messages=[{"role": "user", "content": prompt}]
            )

            return {
                "success": True,
                "response": response.content[0].text,
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                "model": self.model_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        descriptions = {
            "claude-3-5-sonnet-20241022": "Мощная модель для аналитических задач и длинных текстов",
            "claude-3-5-haiku-20241022": "Быстрая модель для простых задач с отличным качеством"
        }
        return descriptions.get(self.model_name, "Продвинутая модель от Anthropic")


class GeminiModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash-exp"):
        super().__init__(api_key, model_name)
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        self.model_type = "text"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            response = await self.model.generate_content_async(prompt)

            return {
                "success": True,
                "response": response.text,
                "model": self.model_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        descriptions = {
            "gemini-2.0-flash-exp": "Быстрая мультимодальная модель от Google",
            "gemini-pro": "Продвинутая модель для сложных задач"
        }
        return descriptions.get(self.model_name, "Мультимодальная модель от Google")


class DeepSeekModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "deepseek-chat"):
        super().__init__(api_key, model_name)
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1"
        self.model_type = "text"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }

                data = {
                    "model": self.model_name,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": kwargs.get("max_tokens", 4000)
                }

                async with session.post(f"{self.base_url}/chat/completions", headers=headers, json=data) as resp:
                    result = await resp.json()

                    if resp.status == 200:
                        return {
                            "success": True,
                            "response": result["choices"][0]["message"]["content"],
                            "tokens_used": result.get("usage", {}).get("total_tokens", 0),
                            "model": self.model_name
                        }
                    else:
                        return {
                            "success": False,
                            "error": result.get("error", {}).get("message", "Unknown error")
                        }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        return "Высокопроизводительная модель с отличным соотношением цена/качество"
