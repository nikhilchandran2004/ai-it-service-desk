"""
Resolution Agent
Uses RAG context (similar tickets) + LLM to generate resolution steps
Now supports both Ollama (local) and OpenAI
"""

import os
import requests
from typing import List, Dict


class ResolutionAgent:
    def __init__(self):
        self.use_ollama = os.getenv("USE_OLLAMA", "true").lower() == "true"
        
        if self.use_ollama:
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
            print(f"✅ Resolution Agent using Ollama: {self.model}")
        else:
            from openai import OpenAI
            self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY required when USE_OLLAMA=false")
            self.client = OpenAI(api_key=api_key)
            print(f"✅ Resolution Agent using OpenAI: {self.model}")

    def _format_similar_context(self, similar_incidents: List[Dict]) -> str:
        if not similar_incidents:
            return "No similar incidents found."
        lines = []
        for i, incident in enumerate(similar_incidents[:3], 1):
            lines.append(f"Incident {i}:")
            lines.append(f"  Description: {incident.get('description', '')[:200]}")
            lines.append(f"  Resolution: {incident.get('resolution', 'N/A')}")
            lines.append(f"  Category: {incident.get('category', 'N/A')}")
        return "\n".join(lines)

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
    
    def run(self, ticket_text: str, category: str, priority: str, similar_incidents: List[Dict]) -> Dict:
        """Generate resolution using LLM (Ollama or OpenAI)"""
        similar_context = self._format_similar_context(similar_incidents)

        prompt = f"""You are an expert IT support engineer. Analyze the following ticket and provide a structured resolution.

TICKET:
{ticket_text}

CATEGORY: {category}
PRIORITY: {priority}

SIMILAR RESOLVED INCIDENTS:
{similar_context}

Based on the above, provide:
1. ROOT CAUSE ANALYSIS (1-2 sentences)
2. STEP-BY-STEP RESOLUTION (numbered, actionable steps)
3. PREVENTIVE MEASURES (1-3 bullet points)

Format your response as:
ROOT_CAUSE: <analysis>
RESOLUTION_STEPS:
1. <step>
2. <step>
3. <step>
PREVENTION:
- <measure>
"""
        
        try:
            if self.use_ollama:
                # Call Ollama
                content = self._call_ollama(prompt)
            else:
                # Call OpenAI
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an expert IT support engineer providing technical solutions."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.2,
                    max_tokens=500
                )
                content = response.choices[0].message.content
            
            if not content:
                raise ValueError("LLM returned empty response")
            
            # Parse root cause from response
            root_cause = "Under investigation"
            if "ROOT_CAUSE:" in content:
                root_cause = content.split("ROOT_CAUSE:")[1].split("\n")[0].strip()

            return {"resolution": content.strip(), "root_cause": root_cause}
            
        except Exception as e:
            raise RuntimeError(f"Failed to generate resolution: {e}")

# Made with Bob
