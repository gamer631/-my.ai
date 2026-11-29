# Optional Ollama embeddings
Install Ollama and a supported embedding model (for example nomic-embed-text), set MYAI_EMBED_MODEL, and use the helper in myai.embeddings. The helper calls Ollama's local /api/embed endpoint. This initial milestone provides a bounded adapter and tests; it is not yet wired into persistence or default retrieval.
