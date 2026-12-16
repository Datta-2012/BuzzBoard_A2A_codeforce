import json
import re


STOPWORDS = {
    "the", "and", "with", "from", "that", "this", "your", "their",
    "for", "are", "you", "our", "all", "major", "after", "into",
    "have", "has", "will", "can", "who", "than", "only"
}


def normalize(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def output_to_text(output):
    return " ".join(
        [
            json.dumps(output.get("positioning", {}), ensure_ascii=False),
            output.get("copy", ""),
            json.dumps(output.get("cta", {}), ensure_ascii=False),
        ]
    )


def structural_validity(output):
    if not isinstance(output, dict):
        return 0.0
    if not isinstance(output.get("positioning"), dict):
        return 0.0
    if not isinstance(output.get("copy"), str) or not output["copy"].strip():
        return 0.0
    if not isinstance(output.get("cta"), dict):
        return 0.0
    if not output["cta"].get("cta_label"):
        return 0.0
    if not output["cta"].get("urgency_line"):
        return 0.0
    return 1.0


def phrase_coverage(required_items, output_text):
    if not required_items:
        return 1.0

    text = normalize(output_text)
    matched = 0

    for item in required_items:
        item_norm = normalize(item)
        if item_norm and item_norm in text:
            matched += 1
            continue

        # Approximation for claims whose exact wording may be paraphrased.
        words = [
            w for w in item_norm.split()
            if len(w) >= 4 and w not in STOPWORDS
        ]
        if words and sum(w in text for w in words) / len(words) >= 0.6:
            matched += 1

    return matched / len(required_items)


def usp_coverage(brief, output):
    usp = brief.get("usp", "")
    parts = [
        p.strip()
        for p in re.split(r",|;|\band\b", usp, flags=re.I)
        if p.strip()
    ]
    return phrase_coverage(parts, output_to_text(output))


def audience_coverage(brief, output):
    audience = normalize(brief.get("audience", ""))
    if not audience:
        return 1.0

    text = normalize(output_to_text(output))
    words = [w for w in audience.split() if len(w) >= 4 and w not in STOPWORDS]
    if not words:
        return 1.0

    return sum(w in text for w in words) / len(words)


def customer_language_coverage(brief, output):
    customer_text = brief.get("existing_customers_say", "")
    if not customer_text:
        return 1.0

    text = normalize(output_to_text(output))
    words = [w for w in normalize(customer_text).split() if len(w) >= 4]
    if not words:
        return 1.0

    return sum(w in text for w in words) / len(words)
