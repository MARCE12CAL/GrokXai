import requests
import json
import time
from typing import Optional, Dict, Any


class GrokClient:
    """Cliente optimizado para Grok API (x.AI) - Alto volumen de producción"""
    
    def __init__(self, api_key: str, timeout: int = 300):
        self.api_key = api_key
        self.base_url = "https://api.x.ai/v1/chat/completions"
        self.timeout = timeout
        
    def generate_content(
        self, 
        prompt: str, 
         model: str = "grok-4-latest",
        temperature: float = 0,
        max_retries: int = 3
    ) -> 'Response':
        """
        Genera contenido con reintentos automáticos y manejo robusto de errores.
        
        Args:
            prompt: Texto de entrada
            model: Modelo a usar
            temperature: Control de aleatoriedad (0 = determinista)
            max_retries: Número máximo de reintentos
            
        Returns:
            Objeto Response con el texto generado
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "Eres un asistente experto en extracción y normalización de datos estructurados de formularios de crédito. Respondes únicamente con tablas markdown sin texto adicional."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": temperature,
            "stream": False
        }
        
        last_error = None
        
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    self.base_url,
                    headers=headers,
                    json=data,
                    timeout=self.timeout
                )
                response.raise_for_status()
                result = response.json()
                
                content = result['choices'][0]['message']['content']
                return Response(content)
                
            except requests.exceptions.Timeout:
                last_error = f"Timeout después de {self.timeout}s (intento {attempt + 1}/{max_retries})"
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    
            except requests.exceptions.RequestException as e:
                error_msg = str(e)
                if hasattr(e, 'response') and e.response is not None:
                    try:
                        error_detail = e.response.json()
                        error_msg = error_detail.get('error', {}).get('message', error_msg)
                    except:
                        error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
                
                last_error = error_msg
                
                if "rate_limit" in error_msg.lower():
                    wait_time = 60 * (attempt + 1)
                    print(f"Rate limit alcanzado. Esperando {wait_time}s...")
                    time.sleep(wait_time)
                elif attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    
            except Exception as e:
                last_error = f"Error inesperado: {str(e)}"
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
        
        raise Exception(f"Error en Grok API después de {max_retries} intentos: {last_error}")


class Response:
    """Objeto de respuesta compatible con interfaz Gemini"""
    
    def __init__(self, text: str):
        self.text = text


class GrokModel:
    """Modelo compatible con interfaz existente"""
    
    def __init__(self, model_name: str, api_key: str):
        self.model_name = model_name
        self.client = GrokClient(api_key)
    
    def generate_content(self, content: str) -> Response:
        """Wrapper para compatibilidad"""
        return self.client.generate_content(content, model=self.model_name)


def list_available_models():
    """Lista modelos disponibles"""
    return ['grok-2-1212', 'grok-4-latest', 'grok-vision-beta'  ]