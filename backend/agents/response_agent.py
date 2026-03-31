"""
Response Agent
Drafts user-facing responses based on resolution and ticket context
Now supports both Ollama (local) and OpenAI
"""

import os
import requests
from typing import Dict


class ResponseAgent:
    def __init__(self):
        self.use_ollama = os.getenv("USE_OLLAMA", "true").lower() == "true"
        
        if self.use_ollama:
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
            print(f"✅ Response Agent using Ollama: {self.model}")
        else:
            from openai import OpenAI
            self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY required when USE_OLLAMA=false")
            self.client = OpenAI(api_key=api_key)
            print(f"✅ Response Agent using OpenAI: {self.model}")
    
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()["response"]
        except Exception as e:
            raise Exception(f"Ollama API error: {e}")

    def run(self, ticket_text: str, resolution: str, priority: str, category: str) -> Dict:
        """Generate user-facing response using OpenAI LLM (no fallback templates)"""
        prompt = f"""You are a professional IT support agent drafting a response to a user.

TICKET: {ticket_text}
CATEGORY: {category}
PRIORITY: {priority}

TECHNICAL RESOLUTION:
{resolution}

Write a professional, empathetic response to the user that:
1. Acknowledges their issue
2. Explains the resolution in user-friendly language (avoid technical jargon)
3. Provides clear next steps
4. Offers further assistance

Keep it concise (3-4 paragraphs) and professional."""

        try:
            if self.use_ollama:
                # Call Ollama
                content = self._call_ollama(prompt)
            else:
                # Call OpenAI
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a professional IT support agent writing user-facing responses."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=400
                )
                content = response.choices[0].message.content
            
            if not content:
                raise ValueError("LLM returned empty response")
            
            return {"response": content.strip()}
            
        except Exception as e:
            raise RuntimeError(f"Failed to generate response: {e}")

# Made with Bob
