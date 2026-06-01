# KeyPool — AI API Key Management

Auto-detect, rotate, and manage LLM API keys across 8 providers.

## Problem
You have 20+ API keys across OpenAI, Anthropic, DeepSeek, Groq, etc. Some are dead. Some hit rate limits. Your agent silently fails because it doesn't know which key works.

## Solution
KeyPool tests every key, rotates exhausted ones, and always returns the best available model. One command.

## Quick Start
```bash
pip install keypool-cli
keypool add dashscope sk-xxx "main key"
keypool test-all
keypool best
```

## Providers
OpenAI | Anthropic | DeepSeek | Groq | DashScope | Gemini | Mistral | NVIDIA

## License
MIT
