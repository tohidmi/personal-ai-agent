"""Personal AI agent with multi-model routing and memory."""
import json, os, requests

API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
MODELS = {"chat": "openai/gpt-4o-mini", "code": "anthropic/claude-sonnet-4", "vision": "google/gemini-2.0-flash-001"}
MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        return json.load(open(MEMORY_FILE, encoding="utf-8"))
    return []

def save_memory(history):
    json.dump(history[-50:], open(MEMORY_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def pick_model(text):
    if any(w in text for w in ["code", "bug", "python", "کد", "برنامه"]):
        return MODELS["code"]
    return MODELS["chat"]

def ask(history, text):
    history.append({"role": "user", "content": text})
    r = requests.post("https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"model": pick_model(text), "messages": history}, timeout=60)
    reply = r.json()["choices"][0]["message"]["content"]
    history.append({"role": "assistant", "content": reply})
    save_memory(history)
    return reply

if __name__ == "__main__":
    history = load_memory()
    print("🤖 Personal AI Agent — type 'exit' to quit")
    while True:
        text = input("You: ").strip()
        if text.lower() in ("exit", "quit"):
            break
        print("Agent:", ask(history, text))
