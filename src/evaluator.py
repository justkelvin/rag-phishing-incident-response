import re
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def cosine_sim_text(embedding_model, text_a, text_b):
    """Compute cosine similarity between two texts."""
    embeddings = embedding_model.encode(
        [text_a, text_b],
        normalize_embeddings=True
    )
    return float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])


def split_answer_into_claims(answer):
    """Split answer into claim-like units."""
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    claims = []

    for line in lines:
        cleaned = re.sub(r"^\s*(\d+\.|\*|-)\s*", "", line).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)

        if len(cleaned.split()) >= 5:
            claims.append(cleaned)

    if not claims and answer.strip():
        claims = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", answer.strip())
            if len(s.split()) >= 5
        ]

    return claims


def is_uncertainty_or_limitation_claim(claim):
    """Detect explicit uncertainty or insufficient-context statements."""
    text = claim.lower()
    markers = [
        "provided context does not",
        "context does not",
        "does not specify",
        "insufficient",
        "not enough information",
        "information is missing",
        "not specifically address",
        "only explicitly listed",
    ]
    return any(marker in text for marker in markers)


def compute_claim_grounding_score(embedding_model, answer, contexts):
    """Faithfulness proxy based on claim-to-context semantic similarity."""
    claims = split_answer_into_claims(answer)

    if not claims:
        return {
            "faithfulness_score": 0.0,
            "number_of_claims": 0,
            "number_of_scored_claims": 0,
            "number_of_limitation_claims": 0,
            "unsupported_claims": [],
            "claim_scores": [],
        }

    limitation_claims = [claim for claim in claims if is_uncertainty_or_limitation_claim(claim)]
    scored_claims = [claim for claim in claims if not is_uncertainty_or_limitation_claim(claim)]

    if not scored_claims:
        return {
            "faithfulness_score": 1.0,
            "number_of_claims": len(claims),
            "number_of_scored_claims": 0,
            "number_of_limitation_claims": len(limitation_claims),
            "unsupported_claims": [],
            "claim_scores": [],
        }

    claim_embeddings = embedding_model.encode(scored_claims, normalize_embeddings=True)
    context_embeddings = embedding_model.encode(contexts, normalize_embeddings=True)

    similarity_matrix = cosine_similarity(claim_embeddings, context_embeddings)
    claim_scores = similarity_matrix.max(axis=1)

    unsupported_claims = []

    for claim, score in zip(scored_claims, claim_scores):
        if score < 0.45:
            unsupported_claims.append({
                "claim": claim,
                "max_context_similarity": float(score),
            })

    return {
        "faithfulness_score": float(np.mean(claim_scores)),
        "number_of_claims": len(claims),
        "number_of_scored_claims": len(scored_claims),
        "number_of_limitation_claims": len(limitation_claims),
        "unsupported_claims": unsupported_claims,
        "claim_scores": [float(score) for score in claim_scores],
    }


def compute_citation_coverage(answer, retrieved_titles):
    """Check whether guideline lines cite retrieved source titles."""
    guideline_lines = []

    for line in answer.splitlines():
        line = line.strip()
        if re.match(r"^(\d+\.|\*|-)\s+", line):
            guideline_lines.append(line)

    if not guideline_lines:
        return {
            "citation_coverage_score": 0.0,
            "number_of_guidelines": 0,
            "number_of_cited_guidelines": 0,
        }

    cited_count = 0

    for line in guideline_lines:
        line_lower = line.lower()

        if any(title.lower() in line_lower for title in retrieved_titles):
            cited_count += 1

    return {
        "citation_coverage_score": cited_count / len(guideline_lines),
        "number_of_guidelines": len(guideline_lines),
        "number_of_cited_guidelines": cited_count,
    }
