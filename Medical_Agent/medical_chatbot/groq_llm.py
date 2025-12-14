# groq_llm.py - Wrappers Groq et LLM
from groq import Groq
from langchain_core.runnables import Runnable
from config import GROQ_API_KEY, LLM_MODEL

class GroqLLM(Runnable):
    """Wrapper Groq compatible LangChain"""
    def __init__(self, api_key=GROQ_API_KEY, model=LLM_MODEL):
        if not api_key:
            raise ValueError("GROQ_API_KEY manquante")
        self.client = Groq(api_key=api_key)
        self.model = model
    
    def invoke(self, input, config=None):
        """Méthode requise par Runnable"""
        if isinstance(input, dict):
            prompt = input.get("prompt", str(input))
        else:
            prompt = str(input)
        
        try:
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.2,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Erreur: {e}"
    
    def generate_completion(self, prompt, max_tokens=500, temperature=0.2):
        """Générer une complétion simple"""
        try:
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Erreur: {str(e)}"