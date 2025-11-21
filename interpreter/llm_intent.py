import requests

API_KEY = "cdd2bfeb-e033-47e4-ae45-87a0f8f123ac"
MODEL = "doubao-seed-1-6-251015"  # 推荐模型

def detect_intent(user_text):
    url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    system_prompt = """你是一个意图分类器。仅输出意图名称之一：
Greeting, AskRefund, AskOrder, Human, Unknown"""

    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text}
        ]
    }

    resp = requests.post(url, json=body, headers=headers).json()
    return resp["choices"][0]["message"]["content"].strip()
