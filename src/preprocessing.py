import re
import hashlib
import pandas as pd


def clean_text(text):
    """
    Light cleaning that preserves source meaning while removing excessive spacing.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +\n", "\n", text)
    return text.strip()


def split_text_into_chunks(text, chunk_size=700, chunk_overlap=120):
    """
    Paragraph-aware chunking with light overlap.
    """
    text = re.sub(r"\n{3,}", "\n\n", text.strip())
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks = []
    current = ""

    for paragraph in paragraphs:
        if len(paragraph) > chunk_size:
            units = re.split(r"(?<=[.!?])\s+", paragraph)
        else:
            units = [paragraph]

        for unit in units:
            if not unit.strip():
                continue

            candidate = (current + "\n\n" + unit).strip() if current else unit.strip()

            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current:
                    chunks.append(current.strip())

                overlap_text = current[-chunk_overlap:].strip() if current else ""
                current = (overlap_text + "\n\n" + unit).strip() if overlap_text else unit.strip()

                while len(current) > chunk_size:
                    chunks.append(current[:chunk_size].strip())
                    current = current[chunk_size - chunk_overlap:].strip()

    if current:
        chunks.append(current.strip())

    return [chunk for chunk in chunks if len(chunk.split()) >= 25]


def make_chunk_id(source_id, chunk_index, chunk_text):
    """Create deterministic chunk ID."""
    short_hash = hashlib.md5(chunk_text.encode("utf-8")).hexdigest()[:8]
    return f"{source_id}_CHUNK_{chunk_index:03d}_{short_hash}"


def create_chunks_dataframe(documents_df, chunk_size=700, chunk_overlap=120):
    """Create a chunk-level dataframe from cleaned documents."""
    rows = []

    for _, row in documents_df.iterrows():
        source_id = str(row["source_id"]).upper()

        text_chunks = split_text_into_chunks(
            row["text"],
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        for i, chunk_text in enumerate(text_chunks, start=1):
            rows.append({
                "chunk_id": make_chunk_id(source_id, i, chunk_text),
                "source_id": source_id,
                "title": row["title"],
                "organization": row["organization"],
                "url": row["url"],
                "source_type": row["source_type"],
                "year_or_last_updated": row["year_or_last_updated"],
                "topic_tags": row["topic_tags"],
                "chunk_index": i,
                "chunk_text": chunk_text,
                "char_count": len(chunk_text),
                "word_count": len(chunk_text.split()),
            })

    return pd.DataFrame(rows)
