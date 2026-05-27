from pathlib import Path

PROJECT_TITLE = "A Retrieval-Augmented Generation System for Phishing Incident Response Guidance in Small and Mid-Sized Organizations"

DOMAIN = "Cybersecurity"
TOPIC = "Phishing incident response guidance for small and mid-sized organizations"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GENERATION_MODEL = "models/gemma-4-26b-a4b-it"

VECTOR_STORE = "ChromaDB"
RETRIEVAL_METHOD = "Dense vector similarity search"

TOP_K = 3
CHUNK_SIZE = 700
CHUNK_OVERLAP = 120

COLLECTION_NAME = "phishing_incident_response_chunks"

EVALUATION_DIMENSIONS = [
    "Context relevance",
    "Answer relevance",
    "Faithfulness",
    "Citation coverage",
]
