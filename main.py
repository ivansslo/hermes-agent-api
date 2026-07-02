from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from typing import List, Optional
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Provider selection
    hf_api_token: Optional[str] = os.getenv("HF_API_TOKEN")
    together_api_key: Optional[str] = os.getenv("TOGETHER_API_KEY")
    openai_api_base: Optional[str] = os.getenv("OPENAI_API_BASE")
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # Model config
    model_name: str = os.getenv("MODEL_NAME", "NousResearch/Hermes-3-Llama-3.1-8B")
    max_tokens: int = int(os.getenv("MAX_TOKENS", "2048"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.7"))

settings = Settings()

app = FastAPI(
    title="Hermes Agent API",
    description="API wrapper for NousResearch Hermes models",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    model: Optional[str] = None

class ChatResponse(BaseModel):
    id: str
    object: str
    created: int
    model: str
    choices: List[dict]

async def call_together_api(messages: List[dict], temperature: float, max_tokens: int, model: str) -> dict:
    """Call Together AI API"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.together.xyz/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.together_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        )
        response.raise_for_status()
        return response.json()

async def call_huggingface_api(messages: List[dict], temperature: float, max_tokens: int, model: str) -> dict:
    """Call Hugging Face Inference API"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"https://api-inference.huggingface.co/models/{model}",
            headers={
                "Authorization": f"Bearer {settings.hf_api_token}",
                "Content-Type": "application/json"
            },
            json={
                "inputs": messages,
                "parameters": {
                    "temperature": temperature,
                    "max_new_tokens": max_tokens,
                    "return_full_text": False
                }
            }
        )
        response.raise_for_status()
        result = response.json()
        
        # Convert HF response format to OpenAI format
        import time
        return {
            "id": "chatcmpl-" + str(int(time.time())),
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": result[0]["generated_text"] if isinstance(result, list) else result["generated_text"]
                },
                "finish_reason": "stop"
            }]
        }

async def call_openai_compatible_api(messages: List[dict], temperature: float, max_tokens: int, model: str) -> dict:
    """Call OpenAI-compatible API"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{settings.openai_api_base}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
        )
        response.raise_for_status()
        return response.json()

@app.get("/")
async def root():
    return {
        "message": "Hermes Agent API is running",
        "status": "healthy",
        "endpoints": {
            "/chat": "POST - Chat completion endpoint",
            "/health": "GET - Health check",
            "/models": "GET - List available models"
        }
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "model": settings.model_name}

@app.get("/models")
async def list_models():
    """List available Hermes models"""
    hermes_models = [
        "NousResearch/Hermes-3-Llama-3.1-8B",
        "NousResearch/Hermes-3-Llama-3.1-70B",
        "NousResearch/Hermes-2-Pro-Llama-3-8B",
        "NousResearch/Hermes-2-Pro-Mistral-7B",
        "NousResearch/Hermes-3-Llama-3.1-405B"
    ]
    return {"models": hermes_models}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat completion endpoint using Hermes model"""
    
    # Validate that at least one API key is configured
    if not (settings.together_api_key or settings.hf_api_token or settings.openai_api_key):
        raise HTTPException(
            status_code=500,
            detail="No API key configured. Set TOGETHER_API_KEY, HF_API_TOKEN, or OPENAI_API_KEY"
        )
    
    # Use provided values or defaults
    temperature = request.temperature if request.temperature is not None else settings.temperature
    max_tokens = request.max_tokens if request.max_tokens is not None else settings.max_tokens
    model = request.model if request.model is not None else settings.model_name
    
    # Convert messages to dict format
    messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
    
    try:
        # Call appropriate API based on available credentials
        if settings.together_api_key:
            result = await call_together_api(messages, temperature, max_tokens, model)
        elif settings.openai_api_key and settings.openai_api_base:
            result = await call_openai_compatible_api(messages, temperature, max_tokens, model)
        elif settings.hf_api_token:
            result = await call_huggingface_api(messages, temperature, max_tokens, model)
        else:
            raise HTTPException(status_code=500, detail="No valid API configuration found")
        
        return result
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"API error: {e.response.text}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal error: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
