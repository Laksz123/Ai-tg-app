from typing import Dict, Optional
from .text_models import GPTModel, ClaudeModel, GeminiModel, DeepSeekModel
from .image_models import FluxModel, DallEModel, MidjourneyModel, ReplicateModel
from .video_models import VeoModel, KlingModel, HailuoModel, PikaModel
from .audio_models import SunoModel
from .base_model import AIModel
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY, DEEPSEEK_API_KEY,
    MIDJOURNEY_API_KEY, FLUX_API_KEY, VEO_API_KEY, KLING_API_KEY,
    HAILUO_API_KEY, PIKA_API_KEY, SUNO_API_KEY, REPLICATE_API_KEY
)

class ModelRegistry:
    def __init__(self):
        self.models: Dict[str, AIModel] = {}
        self._initialize_models()

    def _initialize_models(self):
        if OPENAI_API_KEY:
            self.models["gpt-4o"] = GPTModel(OPENAI_API_KEY, "gpt-4o")
            self.models["gpt-4o-mini"] = GPTModel(OPENAI_API_KEY, "gpt-4o-mini")
            self.models["dall-e-3"] = DallEModel(OPENAI_API_KEY, "dall-e-3")

        if ANTHROPIC_API_KEY:
            self.models["claude-3.5-sonnet"] = ClaudeModel(ANTHROPIC_API_KEY, "claude-3-5-sonnet-20241022")
            self.models["claude-3.5-haiku"] = ClaudeModel(ANTHROPIC_API_KEY, "claude-3-5-haiku-20241022")

        if GOOGLE_API_KEY:
            self.models["gemini-2.0-flash"] = GeminiModel(GOOGLE_API_KEY, "gemini-2.0-flash-exp")

        if DEEPSEEK_API_KEY:
            self.models["deepseek-chat"] = DeepSeekModel(DEEPSEEK_API_KEY, "deepseek-chat")

        if FLUX_API_KEY:
            self.models["flux-pro"] = FluxModel(FLUX_API_KEY, "flux-pro")

        if REPLICATE_API_KEY:
            self.models["stable-diffusion"] = ReplicateModel(REPLICATE_API_KEY, "stability-ai/stable-diffusion")

        if MIDJOURNEY_API_KEY:
            self.models["midjourney"] = MidjourneyModel(MIDJOURNEY_API_KEY)

        if VEO_API_KEY:
            self.models["veo-3"] = VeoModel(VEO_API_KEY)

        if KLING_API_KEY:
            self.models["kling-1.5"] = KlingModel(KLING_API_KEY)

        if HAILUO_API_KEY:
            self.models["hailuo-02"] = HailuoModel(HAILUO_API_KEY)

        if PIKA_API_KEY:
            self.models["pika-1.5"] = PikaModel(PIKA_API_KEY)

        if SUNO_API_KEY:
            self.models["suno-v3.5"] = SunoModel(SUNO_API_KEY)

    def get_model(self, model_id: str) -> Optional[AIModel]:
        return self.models.get(model_id)

    def get_models_by_type(self, model_type: str) -> Dict[str, AIModel]:
        return {k: v for k, v in self.models.items() if v.model_type == model_type}

    def get_all_models(self) -> Dict[str, AIModel]:
        return self.models

    def list_available_models(self) -> Dict[str, list]:
        result = {
            "text": [],
            "image": [],
            "video": [],
            "audio": []
        }

        for model_id, model in self.models.items():
            result[model.model_type].append({
                "id": model_id,
                "name": model.model_name,
                "description": model.get_description()
            })

        return result

model_registry = ModelRegistry()
