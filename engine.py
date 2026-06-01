#!/usr/bin/env python3
"""KeyPool Engine v2"""
import requests, json, os, time

PROVIDERS = {
    "openai": {"base": "https://api.openai.com/v1", "test": "gpt-4o-mini", "auth": "Bearer"},
    "anthropic": {"base": "https://api.anthropic.com/v1", "test": "claude-3-haiku-20240307", "auth": "x-api-key"},
    "deepseek": {"base": "https://api.deepseek.com/v1", "test": "deepseek-chat", "auth": "Bearer"},
    "groq": {"base": "https://api.groq.com/openai/v1", "test": "llama-3.3-70b-versatile", "auth": "Bearer"},
    "dashscope": {"base": "https://dashscope.aliyuncs.com/compatible-mode/v1", "test": "qwen-max", "auth": "Bearer"},
    "gemini": {"base": "https://generativelanguage.googleapis.com/v1beta", "test": "gemini-2.0-flash", "auth": "key"},
    "mistral": {"base": "https://api.mistral.ai/v1", "test": "mistral-small", "auth": "Bearer"},
    "nvidia": {"base": "https://integrate.api.nvidia.com/v1", "test": "meta/llama-3.3-70b-instruct", "auth": "Bearer"},
}

DB = "keys_v2.json"

def load():
    try:
        with open(DB) as f: return json.load(f)
    except: return {"keys": {}, "stats": {"checks": 0, "rotations": 0}}

def save(data):
    with open(DB, "w") as f: json.dump(data, f, indent=2)

def add(provider, api_key, label=""):
    p = PROVIDERS.get(provider)
    if not p: return f"Unknown: {provider}"
    data = load()
    kid = f"{provider}_{api_key[:12]}"
    data["keys"][kid] = {"provider": provider, "key": api_key, "label": label, "status": "untested"}
    save(data)
    return kid

def test(kid):
    data = load(); info = data["keys"].get(kid)
    if not info: return "not_found"
    p = PROVIDERS[info["provider"]]
    try:
        h = {"Content-Type": "application/json"}
        if p["auth"] == "x-api-key": h["x-api-key"] = info["key"]
        elif p["auth"] == "key": pass
        else: h["Authorization"] = f"Bearer {info['key']}"
        body = {"model": p["test"], "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5}
        if info["provider"] == "gemini":
            r = requests.get(f"{p['base']}/models/{p['test']}:generateContent?key={info['key']}", timeout=10)
        elif info["provider"] == "anthropic":
            h["anthropic-version"] = "2023-06-01"
            r = requests.post(f"{p['base']}/messages", headers=h, json={"model":p["test"],"max_tokens":5,"messages":[{"role":"user","content":"hi"}]}, timeout=10)
        else:
            r = requests.post(f"{p['base']}/chat/completions", headers=h, json=body, timeout=10)
        info["status"] = "active" if r.status_code == 200 else "error"
        if r.status_code != 200:
            info["error"] = str(r.json().get("error",{}).get("code","?"))[:60]
    except Exception as e:
        info["status"] = "error"; info["error"] = str(e)[:60]
    info["tested"] = time.time()
    data["stats"]["checks"] += 1
    save(data)
    return info["status"]

def best(provider=None):
    data = load()
    for k, v in data["keys"].items():
        if v.get("status") == "active" and (not provider or v["provider"] == provider):
            return k, v
    return None, None

def rotate(kid):
    data = load(); info = data["keys"].get(kid)
    if info: info["status"] = "exhausted"
    data["stats"]["rotations"] += 1
    save(data)
    return best(info["provider"] if info else None)

def summary():
    data = load()
    keys = data["keys"]
    return {"active": sum(1 for v in keys.values() if v.get("status")=="active"),
            "dead": sum(1 for v in keys.values() if v.get("status")!="active"),
            "total": len(keys), "stats": data["stats"]}
