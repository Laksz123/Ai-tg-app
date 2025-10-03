from typing import Dict, Any
import aiohttp
from .base_model import AIModel

class VideoModel(AIModel):
    def __init__(self, api_key: str, model_name: str):
        super().__init__(api_key, model_name)
        self.model_type = "video"

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "success": False,
            "error": f"{self.model_name} API интеграция в разработке"
        }


class VeoModel(VideoModel):
    def __init__(self, api_key: str):
        super().__init__(api_key, "veo-3")

    def get_description(self) -> str:
        return "Генерация видео от Google с высоким качеством"


class KlingModel(VideoModel):
    def __init__(self, api_key: str):
        super().__init__(api_key, "kling-1.5")

    def get_description(self) -> str:
        return "Быстрая генерация коротких видео"


class HailuoModel(VideoModel):
    def __init__(self, api_key: str):
        super().__init__(api_key, "hailuo-02")

    def get_description(self) -> str:
        return "Генерация видео с реалистичной анимацией"


class PikaModel(VideoModel):
    def __init__(self, api_key: str):
        super().__init__(api_key, "pika-1.5")

    def get_description(self) -> str:
        return "Творческая генерация видео и анимаций"
