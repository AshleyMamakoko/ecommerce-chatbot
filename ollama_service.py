import requests
import json
from config import OLLAMA_HOST, OLLAMA_MODEL, OLLAMA_TIMEOUT, TEMPERATURE, MAX_TOKENS
from monitor import log_event

class OllamaService:
    """
    Service to interact with Ollama LLM with Streaming support.
    """
    
    def __init__(self):
        self.host = OLLAMA_HOST
        self.model = OLLAMA_MODEL
        self.timeout = OLLAMA_TIMEOUT
        self.temperature = TEMPERATURE
        self.max_tokens = MAX_TOKENS
        
    def check_connection(self):
        """Verify Ollama is running."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def generate(self, prompt, system_prompt="", stream=True):
        """
        Streams the response from Ollama line-by-line.
        Yields a dictionary containing text chunks.
        """
        try:
            full_prompt = f"{system_prompt}\n\nUser: {prompt}"
            
            response = requests.post(
                f"{self.host}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens,
                    "stream": stream
                },
                timeout=self.timeout,
                stream=stream
            )
            
            if response.status_code == 200:
                # In stream mode, Ollama sends multiple JSON objects
                for line in response.iter_lines():
                    if line:
                        chunk = json.loads(line.decode('utf-8'))
                        yield {
                            'text': chunk.get('response', ''),
                            'success': True,
                            'done': chunk.get('done', False)
                        }
            else:
                yield {'text': f"Error: {response.status_code}", 'success': False}
                
        except Exception as e:
            log_event('ollama_query', 'error', {'error': str(e)})
            yield {'text': f"Error: {str(e)}", 'success': False}

    def get_response(self, prompt, system_prompt=""):
        """
        Non-streaming helper. Collects all chunks into one response.
        """
        full_text = ""
        for chunk in self.generate(prompt, system_prompt, stream=False):
            if chunk['success']:
                full_text += chunk['text']
        
        return {
            'text': full_text.strip(),
            'success': True if full_text else False,
            'model': self.model
        }

# Global instance
ollama = OllamaService()