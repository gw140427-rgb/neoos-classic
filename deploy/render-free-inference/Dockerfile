FROM ghcr.io/ggml-org/llama.cpp:server
ENTRYPOINT ["/bin/sh", "-c"]
CMD ["exec /app/llama-server -hf tensorblock/Qwen2.5-Coder-0.5B-Instruct-GGUF:Q2_K --host 0.0.0.0 --port ${PORT:-10000} -c 256 --parallel 1 --alias qwen2.5-coder-0.5b"]
