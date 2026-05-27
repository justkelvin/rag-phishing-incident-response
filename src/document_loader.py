from pathlib import Path
import pandas as pd


def load_source_metadata(metadata_path):
    """Load source metadata CSV."""
    return pd.read_csv(metadata_path)


def extract_content_section(text):
    """
    If a source file contains a CONTENT: marker,
    return only the content section.
    """
    marker = "CONTENT:"
    if marker in text:
        return text.split(marker, 1)[1].strip()
    return text.strip()


def load_documents_from_metadata(sources_df, source_dir, clean_fn):
    """
    Load raw source files using metadata and apply a cleaning function.
    """
    source_dir = Path(source_dir)
    documents = []

    for _, row in sources_df.iterrows():
        file_path = source_dir / row["local_file"]
        raw_text = file_path.read_text(encoding="utf-8", errors="ignore")
        content_text = extract_content_section(raw_text)
        cleaned_text = clean_fn(content_text)

        documents.append({
            "source_id": str(row["source_id"]).upper(),
            "title": row["title"],
            "organization": row["organization"],
            "url": row["url"],
            "source_type": row["source_type"],
            "year_or_last_updated": row["year_or_last_updated"],
            "local_file": row["local_file"],
            "topic_tags": row["topic_tags"],
            "text": cleaned_text,
            "char_count": len(cleaned_text),
            "word_count": len(cleaned_text.split()),
        })

    return pd.DataFrame(documents)
