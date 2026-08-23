import httpx
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

import time

class OllamaClient:
    def __init__(self, base_url: str = 'http://localhost:11434', model: str = 'daa-llm'):
        self.base_url = base_url
        self.model = model
        self.timeout = 10.0
        self._last_avail_check = 0.0
        self._is_avail_cached = False

    async def is_available(self) -> bool:
        now = time.time()
        if now - self._last_avail_check < 30.0:
            return self._is_avail_cached

        self._last_avail_check = now
        try:
            timeout = httpx.Timeout(connect=0.5, read=2.0, write=1.0, pool=0.5)
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                self._is_avail_cached = (response.status_code == 200)
                return self._is_avail_cached
        except Exception:
            self._is_avail_cached = False
            return False

    async def generate(self, prompt: str, system: str = None, temperature: float = 0.7) -> str:
        if not await self.is_available():
            raise ConnectionError("Ollama service is not reachable on localhost:11434")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        if system:
            payload["system"] = system

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "")
            except Exception as e:
                logger.error(f"Ollama generation error: {e}")
                raise

    async def generate_json(self, prompt: str, system: str = None) -> Dict[str, Any]:
        if not await self.is_available():
            raise ConnectionError("Ollama service is not reachable on localhost:11434")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {
                "temperature": 0.2
            }
        }
        if system:
            payload["system"] = system

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
                result_text = data.get("response", "")
                
                # Attempt to parse JSON safely
                try:
                    return json.loads(result_text)
                except json.JSONDecodeError:
                    # Basic cleanup in case of markdown wrapping
                    cleaned = result_text.strip().removeprefix('```json').removesuffix('```').strip()
                    return json.loads(cleaned)
                    
            except Exception as e:
                logger.error(f"Ollama JSON generation error: {e}")
                raise
