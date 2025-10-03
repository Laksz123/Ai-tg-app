from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

class AIModel(ABC):
    def __init__(self, api_key: str, model_name: str):
        self.api_key = api_key
        self.model_name = model_name
        self.model_type = "text"

    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        pass

    def get_description(self) -> str:
        return "AI model"

    def get_model_type(self) -> str:
        return self.model_type
