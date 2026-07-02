# 🤖 Hermes Agent API

API wrapper untuk **NousResearch Hermes** models yang bisa di-deploy di **Render.com** sebagai Web Service.

## ✨ Fitur

- 🔄 Support multiple providers (Together AI, Hugging Face, OpenAI-compatible)
- ⚡ FastAPI-based dengan performance tinggi
- 🐳 Docker-ready untuk deployment
- 🌐 CORS enabled
- 🏥 Health check endpoint
- 📋 Model listing endpoint

---

## 🛠️ Cara Build & Setup

### Prasyarat

- Python 3.11+
- Docker (untuk deploy via container)
- Akun [Render.com](https://render.com)
- API Key dari salah satu provider:
  - [Together AI](https://www.together.ai/) *(Recommended)*
  - [Hugging Face](https://huggingface.co/)
  - OpenAI-compatible provider lainnya

---

### 📦 Build Lokal

#### 1. Clone Repository
```bash
git clone https://github.com/ivansslo/hermes-agent-api.git
cd hermes-agent-api
```

#### 2. Setup Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# atau
.venv\Scripts\activate     # Windows
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Setup Environment Variables
```bash
cp .env.example .env
```

Edit file `.env` dan isi API key Anda:
```env
# Pilih SALAH SATU provider (recommended: Together AI)
TOGETHER_API_KEY=your_together_api_key_here

# Atau Hugging Face
HF_API_TOKEN=your_huggingface_token_here

# Atau OpenAI-compatible
OPENAI_API_BASE=https://api.together.xyz/v1
OPENAI_API_KEY=your_api_key_here

# Model config
MODEL_NAME=NousResearch/Hermes-3-Llama-3.1-8B
MAX_TOKENS=2048
TEMPERATURE=0.7
```

#### 5. Jalankan Server
```bash
python main.py
```

Server akan berjalan di `http://localhost:8000`

#### 6. Test API
```bash
# Health check
curl http://localhost:8000/health

# Chat completion
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"}
    ]
  }'
```

---

### 🐳 Build dengan Docker

#### 1. Build Docker Image
```bash
docker build -t hermes-agent-api .
```

#### 2. Run Docker Container
```bash
docker run -p 8000:8000 \
  -e TOGETHER_API_KEY=your_key_here \
  -e MODEL_NAME=NousResearch/Hermes-3-Llama-3.1-8B \
  hermes-agent-api
```

#### 3. Atau dengan .env file
```bash
docker run -p 8000:8000 --env-file .env hermes-agent-api
```

---

### 🚀 Deploy ke Render.com

#### Cara 1: Via Dashboard (Recommended)

1. **Push code ke GitHub** (repo ini)

2. **Buat Web Service di Render**
   - Login ke [Render Dashboard](https://dashboard.render.com)
   - Klik **New +** → **Web Service**
   - Connect repository GitHub `ivansslo/hermes-agent-api`
   - Render otomatis detect `Dockerfile`

3. **Konfigurasi Service**
   - **Name**: `hermes-agent-api`
   - **Region**: Pilih yang terdekat
   - **Branch**: `main`
   - **Runtime**: `Docker`
   - **Build Command**: (otomatis dari Dockerfile)
   - **Start Command**: (otomatis dari Dockerfile)

4. **Tambahkan Environment Variables** di tab "Environment":
   ```
   TOGETHER_API_KEY = your_together_api_key
   MODEL_NAME = NousResearch/Hermes-3-Llama-3.1-8B
   MAX_TOKENS = 2048
   TEMPERATURE = 0.7
   ```

5. **Klik "Create Web Service"**

6. **Tunggu deploy selesai** (~2-5 menit)

7. **Test API** di URL yang diberikan Render:
   ```
   https://hermes-agent-api.onrender.com/health
   ```

#### Cara 2: Via Render Blueprint

```bash
# Install Render CLI
npm install -g @renderinc/cli

# Login
render login

# Apply blueprint
render blueprints apply -f render.yaml
```

---

## 📡 API Endpoints

### 1. Root - Info API
```bash
GET /
```
Response:
```json
{
  "message": "Hermes Agent API is running",
  "status": "healthy",
  "endpoints": {
    "/chat": "POST - Chat completion endpoint",
    "/health": "GET - Health check",
    "/models": "GET - List available models"
  }
}
```

### 2. Chat Completion
```bash
POST /chat
```

Request body:
```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Jelaskan tentang machine learning"}
  ],
  "temperature": 0.7,
  "max_tokens": 2048,
  "model": "NousResearch/Hermes-3-Llama-3.1-8B"
}
```

Response:
```json
{
  "id": "chatcmpl-1234567890",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "NousResearch/Hermes-3-Llama-3.1-8B",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Machine learning adalah..."
      },
      "finish_reason": "stop"
    }
  ]
}
```

### 3. Health Check
```bash
GET /health
```

### 4. List Models
```bash
GET /models
```

---

## 🔧 Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TOGETHER_API_KEY` | Optional* | - | Together AI API key |
| `HF_API_TOKEN` | Optional* | - | Hugging Face API token |
| `OPENAI_API_BASE` | Optional | - | OpenAI-compatible API base URL |
| `OPENAI_API_KEY` | Optional* | - | OpenAI-compatible API key |
| `MODEL_NAME` | No | `NousResearch/Hermes-3-Llama-3.1-8B` | Model yang digunakan |
| `MAX_TOKENS` | No | `2048` | Max tokens untuk response |
| `TEMPERATURE` | No | `0.7` | Sampling temperature |
| `PORT` | No | `8000` | Port server |

**\*** Setidaknya satu API key harus di-set

---

## 📝 Contoh Penggunaan

### Python
```python
import requests

response = requests.post(
    "https://hermes-agent-api.onrender.com/chat",
    json={
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Halo!"}
        ]
    }
)

print(response.json())
```

### JavaScript/Node.js
```javascript
const response = await fetch('https://hermes-agent-api.onrender.com/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    messages: [
      { role: 'system', content: 'You are a helpful assistant.' },
      { role: 'user', content: 'Halo!' }
    ]
  })
});

const data = await response.json();
console.log(data);
```

### cURL
```bash
curl -X POST https://hermes-agent-api.onrender.com/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Halo!"}
    ]
  }'
```

---

## 🐛 Troubleshooting

### Build Issues
- **`ModuleNotFoundError`**: Pastikan semua dependencies terinstall
  ```bash
  pip install -r requirements.txt
  ```

- **Docker build failed**: Cek log error dan pastikan `requirements.txt` valid

### Runtime Issues
- **`500 Internal Error`**: Cek apakah API key sudah di-set
- **Timeout**: Render free tier timeout 30 detik, gunakan paid plan jika perlu
- **Rate limiting**: Upgrade plan Together AI atau HF jika rate limit tercapai

### Debug Mode
```bash
# Jalankan dengan verbose logging
uvicorn main:app --host 0.0.0.0 --port 8000 --log-level debug
```

---

## 📄 License

MIT

---

## 👤 Author

- GitHub: [@ivansslo](https://github.com/ivansslo)
