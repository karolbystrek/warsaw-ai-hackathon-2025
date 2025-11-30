import re
import spacy
from typing import List, Dict, Tuple, Optional

nlp = spacy.load("pl_core_news_lg")

def recognize_entities(text: str) -> List[Dict]:
    """
    Identifies various types of entities in a given text using NER and regex for URLs.
    """
    doc = nlp(text)
    entities = []

    # NER-based entity recognition
    for ent in doc.ents:
        # Exclude MONEY and DATE entities from being picked up by NER
        if ent.label_ not in ["MONEY", "DATE"]:
            entity = {
                "type": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char,
                "text": ent.text,
            }
            entities.append(entity)

    url_pattern = re.compile(
        r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+"
    )
    email_pattern = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")

    for pattern, entity_type in [
        (url_pattern, "URL"),
        (email_pattern, "EMAIL"),
    ]:
        for match in pattern.finditer(text):
            entity = {
                "type": entity_type,
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
            }
            entities.append(entity)

    # Sort entities by their starting position
    entities.sort(key=lambda x: x["start"])

    return entities

def anonymize(text: str, global_map: Optional[Dict[str, str]] = None) -> Tuple[str, Dict[str, str]]:
    """
    Anonymizes the given text using a global mapping strategy.
    
    Args:
        text: The text to be anonymized.
        global_map: A dictionary mapping ORIGINAL entity text to PLACEHOLDER (reverse of typical map).
                    e.g. {"Jan Kowalski": "[ENTITY_persName_1]"}
                    If None, starts fresh.
    
    Returns:
        A tuple containing:
        1. The anonymized text.
        2. The UPDATED global map (original -> placeholder).
    """
    if global_map is None:
        global_map = {}
        
    # Create a reverse lookup for counting (placeholder prefix -> count)
    # We need to know the next index for each entity type.
    # e.g. "ENTITY_persName" -> 5
    entity_counters = {}
    
    # Initialize counters based on existing global_map
    for original, placeholder in global_map.items():
        # Extract type and index from placeholder: [ENTITY_TYPE_INDEX]
        # Regex to parse [ENTITY_persName_123]
        match = re.match(r"\[ENTITY_(.+)_\d+\]", placeholder)
        if match:
            e_type = match.group(1)
            # Find the number at the end
            num_match = re.search(r"_(\d+)\]$", placeholder)
            if num_match:
                idx = int(num_match.group(1))
                if e_type not in entity_counters:
                    entity_counters[e_type] = idx
                else:
                    entity_counters[e_type] = max(entity_counters[e_type], idx)

    entities = recognize_entities(text)
    
    # We process entities from end to start to preserve indices during replacement
    for entity in reversed(entities):
        original_text = entity["text"]
        entity_type = entity["type"]
        
        # Check if this specific text is already mapped
        if original_text in global_map:
            placeholder = global_map[original_text]
        else:
            # New entity, increment counter
            if entity_type not in entity_counters:
                entity_counters[entity_type] = 0
            
            entity_counters[entity_type] += 1
            new_index = entity_counters[entity_type]
            
            placeholder = f"[ENTITY_{entity_type}_{new_index}]"
            global_map[original_text] = placeholder
        
        # Replace in text
        text = text[: entity["start"]] + placeholder + text[entity["end"] :]
        
    return text, global_map

def deanonymize(anonymized_text: str, anonymization_map: Dict[str, str]) -> str:
    """
    Restores the original text.
    anonymization_map here is expected to be Placeholder -> Original.
    Only processes keys that look like placeholders (start with [ENTITY_).
    """
    for placeholder, original in anonymization_map.items():
        # Skip non-placeholder keys (like _llm_summary, _llm_client, etc.)
        if not isinstance(placeholder, str) or not placeholder.startswith("[ENTITY_"):
            continue
        # Skip if original is not a string (safety check)
        if not isinstance(original, str):
            continue
        anonymized_text = anonymized_text.replace(placeholder, original)
    return anonymized_text


def unfuck_with_or_without_braces(anonymized_text: str, anonymization_map: Dict[str, str]) -> str:
    """
    Restores the original text.
    anonymization_map here is expected to be Placeholder -> Original.
    Only processes keys that look like placeholders (start with [ENTITY_).
    """
    for placeholder, original in anonymization_map.items():
        # Skip non-placeholder keys (like _llm_summary, _llm_client, etc.)
        if not isinstance(placeholder, str) or not placeholder.startswith("[ENTITY_"):
            continue
        # Skip if original is not a string (safety check)
        if not isinstance(original, str):
            continue
        anonymized_text = anonymized_text.replace(placeholder, original)
        # anonymized_text = anonymized_text.replace(placeholder[1:-1], original) # TODO uncomment???
    return anonymized_text
