from google.genai import types
import time


def format_retrieved_context(retrieved_items):
    """Format retrieved chunks into a prompt context block."""
    context_blocks = []

    for item in retrieved_items:
        block = f"""
[Context {item["rank"]}]
Source ID: {item["source_id"]}
Organization: {item["organization"]}
Title: {item["title"]}
Chunk ID: {item["chunk_id"]}

Text:
{item["text"]}
""".strip()

        context_blocks.append(block)

    return "\n\n" + ("\n\n" + "-" * 80 + "\n\n").join(context_blocks)


def build_generation_prompt(query, retrieved_items):
    """Build strict source-grounded RAG prompt."""
    context = format_retrieved_context(retrieved_items)

    return f"""
You are a cybersecurity incident response assistant helping small and mid-sized organizations.

Use ONLY the retrieved context provided below.
Do NOT invent facts, tools, legal requirements, or procedures that are not supported by the context.
If the context is insufficient, clearly say what information is missing.
Generate practical guidance for a cybersecurity practitioner.

Required answer format:
1. Start with a one-sentence direct answer.
2. Provide 3 to 5 actionable guidelines.
3. Each guideline must cite the source title in parentheses.
4. Keep the answer concise and operational.
5. Do not mention that you are an AI model.

Practitioner query:
{query}

Retrieved context:
{context}

Answer:
""".strip()


def generate_guidelines(
    client,
    query,
    retrieved_items,
    model_name,
    temperature=0.2,
    max_output_tokens=700,
    retry_delay=5,
    max_retries=2,
):
    """Generate source-grounded guidelines using Google Gen AI SDK."""
    prompt = build_generation_prompt(query, retrieved_items)
    last_error = None

    for attempt in range(max_retries + 1):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )
            )

            answer_text = getattr(response, "text", None) or str(response)

            return {
                "query": query,
                "answer": answer_text.strip(),
                "model": model_name,
                "temperature": temperature,
                "max_output_tokens": max_output_tokens,
                "prompt": prompt,
                "error": None,
            }

        except Exception as e:
            last_error = str(e)

            if attempt < max_retries:
                time.sleep(retry_delay)

    return {
        "query": query,
        "answer": "",
        "model": model_name,
        "temperature": temperature,
        "max_output_tokens": max_output_tokens,
        "prompt": prompt,
        "error": last_error,
    }
