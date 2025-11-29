import json
import os
import glob
import sys
import re

# Add project root to sys.path so we can import backend modules
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

from backend.app.utils.text_anonymizer.core import anonymize

def anonymize_dataset():
    source_dir = os.path.join(project_root, "parsed_dataset")
    target_dir = os.path.join(project_root, "anonymized_dataset_global")
    # Map file location
    map_file_path = os.path.join(project_root, "global_anonymization_map.json")
    
    os.makedirs(target_dir, exist_ok=True)
    print(f"Reading from: {source_dir}")
    print(f"Writing to: {target_dir}")
    
    # Load existing global map if it exists (Original -> Placeholder)
    global_map = {}
    if os.path.exists(map_file_path):
        print(f"Loading global map from {map_file_path}...")
        with open(map_file_path, 'r', encoding='utf-8') as f:
            # The file is currently saved as Original -> Placeholder (e.g., "Piotr": "ENTITY_1")
            # The user wants the file to be saved as Placeholder -> Original (e.g. "ENTITY_1": "Piotr")
            # BUT our logic internally works with Original -> Placeholder to find duplicates.
            # So we load it, check format, and flip it if needed for internal logic.
            
            loaded_map = json.load(f)
            if not loaded_map:
                global_map = {}
            else:
                first_key = next(iter(loaded_map))
                # If key looks like [ENTITY_...], then it's Placeholder -> Original (Reverse map)
                # We need Original -> Placeholder for anonymization logic
                if first_key.startswith("[ENTITY_"):
                    global_map = {v: k for k, v in loaded_map.items()}
                else:
                    global_map = loaded_map
    else:
        print("No existing global map found. Starting fresh.")
    
    json_files = glob.glob(os.path.join(source_dir, "*.json"))
    # Sort to ensure deterministic processing order
    json_files.sort() 
    
    print(f"Found {len(json_files)} JSON files.")
    
    total_emails = 0
    FIELD_SEPARATOR = " |||SEP||| "
    
    for file_path in json_files:
        filename = os.path.basename(file_path)
        print(f"Processing {filename}...")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                emails = json.load(f)
                
            anonymized_emails = []
            
            for email in emails:
                from_val = email.get("from", "") or ""
                
                to_list = email.get("to", []) or []
                to_str = " ;;; ".join(to_list) 
                
                cc_list = email.get("CC") or []
                if cc_list is None: cc_list = []
                cc_str = " ;;; ".join(cc_list)
                
                topic_val = email.get("topic", "") or ""
                content_val = email.get("content", "") or ""
                
                full_text = (
                    from_val + FIELD_SEPARATOR +
                    to_str + FIELD_SEPARATOR +
                    cc_str + FIELD_SEPARATOR +
                    topic_val + FIELD_SEPARATOR +
                    content_val
                )
                
                # Pass global_map to anonymize function
                # It returns updated text and the updated global_map (Original -> Placeholder)
                anonymized_blob, global_map = anonymize(full_text, global_map)
                
                parts = anonymized_blob.split(FIELD_SEPARATOR)
                
                if len(parts) != 5:
                    print(f"Warning: Split count mismatch in {filename}. Expected 5 parts, got {len(parts)}. Fallback to empty strings.")
                    parts = [""] * 5
                
                from_anon = parts[0]
                to_anon_str = parts[1]
                cc_anon_str = parts[2]
                topic_anon = parts[3]
                content_anon = parts[4]
                
                to_anon_list = [x for x in to_anon_str.split(" ;;; ") if x] if to_anon_str else []
                cc_anon_list = [x for x in cc_anon_str.split(" ;;; ") if x] if cc_anon_str else None
                if email.get("CC") is None:
                    cc_anon_list = None 
                elif not cc_anon_list and not cc_str:
                     cc_anon_list = [] 

                # Date anonymization? 
                # The user asked "how to change so date is being hidden?".
                # Typically date metadata is kept, but if they want to anonymize it, 
                # we should probably replace it or shift it. 
                # However, in the provided JSON structure, "date" is a separate field.
                # If the user means DATES inside the TEXT content (which seems to be the case from the snippet),
                # then we need to make sure NER is catching dates. Spacy has 'DATE' entity.
                # But '03.' and '01.' looking like dates being caught might be what the user is referring to in the snippet.
                # If they want to AVOID hiding dates (e.g. "03." -> "[ENTITY_date_7]"), they need to filter that entity type out in core.py.
                # BUT the query says "how to change so date is being hidden?", implying they WANT it hidden?
                # Wait, the snippet shows: "03.": "[ENTITY_date_7]". This means it IS being hidden.
                # If the user asks "how to change so date is being hidden?", maybe they mean the METADATA date field?
                # OR maybe they mean "how to change so date is NOT being hidden?".
                # Given the snippet showing it IS hidden, and the question, I assume they might want to control it.
                # BUT re-reading: "how to change so date is being hidden?" usually implies it isn't.
                # Ah, maybe they mean the 'date' field in the JSON?
                # "date": "2025-02-03T09:20:00"
                # If they want that hidden, we need to change it here.
                # Let's assume they want to anonymize the JSON 'date' field too, or perhaps verify if NER captures text dates properly.
                
                # Re-reading the prompt: "also 'Piotr Lis': '[ENTITY_persName_156]', this needs to be flipped"
                # This refers to the JSON map output format.
                
                # For the date question: The user highlighted the map entry "03.": "[ENTITY_date_7]".
                # This suggests Spacy captured "03." as a DATE entity.
                # If the user wants to PREVENT this (often short numbers aren't real dates), they should filter DATE entities in core.py
                # OR if they want to hide the top-level "date" field in the JSON, we do that here.
                # Let's assume they want to STOP hiding "03." etc if they are just numbers, OR they want to hide the main date field.
                # Let's do the map flip first as requested.
                
                new_email = {
                    "from": from_anon,
                    "to": to_anon_list,
                    "date": email.get("date"), # Currently NOT anonymized
                    "CC": cc_anon_list,
                    "topic": topic_anon,
                    "content": content_anon
                }
                
                anonymized_emails.append(new_email)
                
            output_path = os.path.join(target_dir, filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(anonymized_emails, f, indent=2, ensure_ascii=False)
                
            total_emails += len(anonymized_emails)
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")
    
    # Save the global map FLIPPED (Placeholder -> Original)
    # Current global_map is Original -> Placeholder
    reverse_map = {v: k for k, v in global_map.items()}
    
    print(f"Saving global map to {map_file_path} (Entries: {len(reverse_map)})...")
    with open(map_file_path, 'w', encoding='utf-8') as f:
        json.dump(reverse_map, f, indent=2, ensure_ascii=False)
        
    print(f"\nDone. Processed {total_emails} emails.")

if __name__ == "__main__":
    import re 
    anonymize_dataset()
