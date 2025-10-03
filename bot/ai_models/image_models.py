from typing import Dict, Any
import asyncio
import aiohttp
from .base_model import AIModel


class FluxModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "flux-pro"):
        super().__init__(api_key, model_name)
        self.model_type = "image"
        self.base_url = "https://api.bfl.ml/v1"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "X-Key": self.api_key,
                    "Content-Type": "application/json"
                }

                data = {
                    "prompt": prompt,
                    "width": kwargs.get("width", 1024),
                    "height": kwargs.get("height", 1024)
                }

                async with session.post(f"{self.base_url}/flux-pro", headers=headers, json=data) as resp:
                    result = await resp.json()

                    if resp.status == 200:
                        return {
                            "success": True,
                            "file_url": result.get("result", {}).get("sample"),
                            "model": self.model_name
                        }
                    else:
                        return {
                            "success": False,
                            "error": result.get("error", "Unknown error")
                        }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        return "Быстрая генерация высококачественных изображений"


class MidjourneyModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "midjourney"):
        super().__init__(api_key, model_name)
        self.model_type = "image"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "success": False,
            "error": "Midjourney API интеграция в разработке"
        }

    def get_description(self) -> str:
        return "Художественная генерация изображений высочайшего качества"


class DallEModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "dall-e-3"):
        super().__init__(api_key, model_name)
        self.model_type = "image"
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(api_key=api_key)

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            response = await self.client.images.generate(
                model=self.model_name,
                prompt=prompt,
                size=kwargs.get("size", "1024x1024"),
                quality=kwargs.get("quality", "standard"),
                n=1
            )

            return {
                "success": True,
                "file_url": response.data[0].url,
                "model": self.model_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        return "Высококачественная генерация изображений от OpenAI"


class ReplicateModel(AIModel):
    def __init__(self, api_key: str, model_name: str = "stability-ai/stable-diffusion"):
        super().__init__(api_key, model_name)
        self.model_type = "image"
        self.base_url = "https://api.replicate.com/v1"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Token {self.api_key}",
                    "Content-Type": "application/json"
                }

                # Создаем предикцию
                data = {
                    "version": "39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
                    "input": {
                        "prompt": prompt,
                        "width": kwargs.get("width", 512),
                        "height": kwargs.get("height", 512)
                    }
                }

                # Запускаем предикцию
                async with session.post(
                    f"{self.base_url}/predictions",
                    headers=headers,
                    json=data
                ) as resp:
                    result = await resp.json()

                    if resp.status == 201:
                        prediction_url = result["urls"]["get"]

                        # Ожидаем завершения генерации
                        for _ in range(30):  # Максимум 30 попыток
                            await asyncio.sleep(2)

                            async with session.get(prediction_url, headers=headers) as status_resp:
                                status_result = await status_resp.json()

                                if status_result["status"] == "succeeded":
                                    return {
                                        "success": True,
                                        "file_url": status_result["output"][0],
                                        "model": self.model_name
                                    }
                                elif status_result["status"] == "failed":
                                    return {
                                        "success": False,
                                        "error": status_result.get("error", "Generation failed")
                                    }

                        return {
                            "success": False,
                            "error": "Generation timeout"
                        }
                    else:
                        return {
                            "success": False,
                            "error": result.get("detail", "API error")
                        }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_description(self) -> str:
        return "Генерация изображений через Replicate (318 изображений за $1)"
