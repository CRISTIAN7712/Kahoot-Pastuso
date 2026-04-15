import requests
import json
import time
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODELOS = [
    "meta-llama/llama-3-8b-instruct:free",   # 🔥 principal (rápido)
    "mistralai/mistral-7b-instruct:free",    # 🔁 fallback
    "nvidia/nemotron-3-super-120b-a12b:free" # 🧠 último recurso
]

def call_llm(prompt, max_retries=5):
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    
    for attempt in range(max_retries):
        model = MODELOS[attempt % len(MODELOS)]
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        
        try:
            response = requests.post(
                url,
                headers=headers,
                data=json.dumps(payload)
            )
            
            # 🔥 manejo de rate limit
            if response.status_code == 429:
                print(f"⚠️ Rate limit con {model}")
                time.sleep(2 + attempt * 2)
                continue
            
            if response.status_code != 200:
                print(f"❌ HTTP {response.status_code}: {response.text}")
                continue
            
            res_json = response.json()
            
            if "error" in res_json:
                print("❌ OpenRouter error:", res_json)
                continue
            
            return res_json["choices"][0]["message"]["content"]
        
        except Exception as e:
            print("❌ Exception:", e)
            time.sleep(1)
    
    # 🔥 fallback final (NUNCA romper la app)
    return "😅 El pastuso se quedó pensando... intenta otra vez"