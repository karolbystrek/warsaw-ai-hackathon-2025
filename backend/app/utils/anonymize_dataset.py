import json
import os
import glob
import sys

# Add project root to sys.path so we can import backend modules
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

from backend.app.utils.text_anonymizer.core import anonymize

def anonymize_dataset():
    source_dir = os.path.join(project_root, "parsed_dataset")
    target_dir = os.path.join(project_root, "anonymized_dataset")
    
    os.makedirs(target_dir, exist_ok=True)
    print(f"Reading from: {source_dir}")
    print(f"Writing to: {target_dir}")
    
    json_files = glob.glob(os.path.join(source_dir, "*.json"))
    print(f"Found {len(json_files)} JSON files.")
    
    total_emails = 0
    
    # Use a unique separator that is unlikely to appear in email text
    FIELD_SEPARATOR = " |||SEP||| "
    
    for file_path in json_files:
        filename = os.path.basename(file_path)
        print(f"Processing {filename}...")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                emails = json.load(f)
                
            anonymized_emails = []
            
            for email in emails:
                # Prepare fields for concatenation
                # We need to keep track of order to split them back correctly
                
                from_val = email.get("from", "") or ""
                
                # Handle list fields by joining them with a sub-separator or just treat as list of strings
                # Simpler approach: Flatten everything into one string
                
                to_list = email.get("to", []) or []
                to_str = " ;;; ".join(to_list) # internal separator for list
                
                cc_list = email.get("CC") or [] # CC might be None in json, but get defaults to None? 
                # email.get("CC") returns None if key exists and is null, or default if key missing.
                if cc_list is None: cc_list = []
                cc_str = " ;;; ".join(cc_list)
                
                topic_val = email.get("topic", "") or ""
                content_val = email.get("content", "") or ""
                
                # Concatenate all text
                # Structure: FROM |||SEP||| TO_LIST |||SEP||| CC_LIST |||SEP||| TOPIC |||SEP||| CONTENT
                full_text = (
                    from_val + FIELD_SEPARATOR +
                    to_str + FIELD_SEPARATOR +
                    cc_str + FIELD_SEPARATOR +
                    topic_val + FIELD_SEPARATOR +
                    content_val
                )
                
                # Anonymize the whole blob
                anonymized_blob, map_data = anonymize(full_text)
                
                # Split back
                parts = anonymized_blob.split(FIELD_SEPARATOR)
                
                # Safety check if separator was somehow anonymized or messed up (unlikely but possible if SEP looks like entity)
                # " |||SEP||| " is unlikely to be an entity.
                
                if len(parts) != 5:
                    print(f"Warning: Split count mismatch in {filename}. Expected 5 parts, got {len(parts)}. Fallback to empty strings.")
                    # This is a critical failure case, ideally we handle it better, but for now:
                    # If split failed, we probably can't recover the exact fields easily.
                    # Let's try to preserve what we can or leave blank to avoid crashing.
                    parts = [""] * 5
                
                from_anon = parts[0]
                to_anon_str = parts[1]
                cc_anon_str = parts[2]
                topic_anon = parts[3]
                content_anon = parts[4]
                
                # Reconstruct lists
                to_anon_list = [x for x in to_anon_str.split(" ;;; ") if x] if to_anon_str else []
                cc_anon_list = [x for x in cc_anon_str.split(" ;;; ") if x] if cc_anon_str else None
                # Note: Original CC might have been None or [], we can check original to decide if we return None or []
                if email.get("CC") is None:
                    cc_anon_list = None # restore null if it was null
                elif not cc_anon_list and not cc_str:
                     cc_anon_list = [] # empty list if it was empty
                
                
                new_email = {
                    "from": from_anon,
                    "to": to_anon_list,
                    "date": email.get("date"),
                    "CC": cc_anon_list,
                    "topic": topic_anon,
                    "content": content_anon,
                    "anonymization_map": map_data
                }
                
                anonymized_emails.append(new_email)
                
            output_path = os.path.join(target_dir, filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(anonymized_emails, f, indent=2, ensure_ascii=False)
                
            total_emails += len(anonymized_emails)
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            
    print(f"\nDone. Processed {total_emails} emails.")

if __name__ == "__main__":
    anonymize_dataset()
