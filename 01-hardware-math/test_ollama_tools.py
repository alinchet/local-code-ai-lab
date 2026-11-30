import json
import os
import time
import httpx

BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
MODEL = os.getenv("LLM_MODEL", "qwen2.5-coder:7b")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_ibm_spec",
            "description": "Recherche le comportement officiel d'une option Mainframe IBM.",
            "parameters": {
                "type": "object",
                "properties": {
                    "utility": {"type": "string", "description": "Nom de l'utilitaire"},
                    "option": {"type": "string", "description": "Option à vérifier"},
                },
                "required": ["utility", "option"],
            },
        },
    }
]

payload = {
    "model": MODEL,
    "temperature": 0.0,
    "messages": [
        {
            "role": "system",
            "content": "Tu es un assistant de développement. Utilise les outils disponibles avant de répondre.",
        },
        {
            "role": "user",
            "content": "Un client veut ajouter l'option PARM_ALIGN dans l'utilitaire SORTUTIL. Vérifie d'abord la spec IBM.",
        },
    ],
    "tools": TOOLS,
    "tool_choice": "auto",
}

t0 = time.perf_counter()
resp = httpx.post(f"{BASE_URL}/chat/completions", json=payload, timeout=120.0)
elapsed = time.perf_counter() - t0
resp.raise_for_status()
data = resp.json()

msg = data["choices"][0]["message"]
print(f"Temps de réponse : {elapsed:.2f}s")
print(f"Usage tokens     : {data.get('usage')}")
print("Tool calls reçus :", json.dumps(msg.get("tool_calls"), indent=2, ensure_ascii=False))