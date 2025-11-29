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
            loaded_map = json.load(f)
            if not loaded_map:
                global_map = {}
            else:
                # Check direction: if keys look like placeholders, it is Placeholder -> Original (Saved Format)
                # We need Original -> Placeholder (Working Format)
                first_key = next(iter(loaded_map))
                if first_key.startswith("[ENTITY_"):
                    global_map = {v: k for k, v in loaded_map.items()}
                else:
                    global_map = loaded_map
    else:
        print("No existing global map found. Starting fresh.")
    
    json_files = glob.glob(os.path.join(source_dir, "*.json"))
    json_files.sort() 
    
    print(f"Found {len(json_files)} JSON files.")
    
    total_emails = 0
    
    for file_path in json_files:
        filename = os.path.basename(file_path)
        print(f"Processing {filename}...")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                emails = json.load(f)
                
            anonymized_emails = []
            
            for email in emails:
                # Process fields sequentially, updating global_map as we go.
                # This ensures consistency (same name = same placeholder) without concatenation risks.

                # 1. From
                from_val = email.get("from", "") or ""
                from_anon, global_map = anonymize(from_val, global_map)
                
                # 2. To (List)
                to_list = email.get("to", []) or []
                to_anon_list = []
                for recip in to_list:
                    recip_anon, global_map = anonymize(recip, global_map)
                    to_anon_list.append(recip_anon)
                
                # 3. CC (List)
                cc_list = email.get("CC") # Can be None
                cc_anon_list = None
                
                if cc_list is not None:
                    cc_anon_list = []
                    for recip in cc_list:
                        recip_anon, global_map = anonymize(recip, global_map)
                        cc_anon_list.append(recip_anon)
                
                # 4. Topic
                topic_val = email.get("topic", "") or ""
                topic_anon, global_map = anonymize(topic_val, global_map)
                
                # 5. Content
                content_val = email.get("content", "") or ""
                content_anon, global_map = anonymize(content_val, global_map)
                
                new_email = {
                    "from": from_anon,
                    "to": to_anon_list,
                    "date": email.get("date"),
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
            import traceback
            traceback.print_exc()
    
    # Save the global map FLIPPED (Placeholder -> Original)
    reverse_map = {v: k for k, v in global_map.items()}
    
    print(f"Saving global map to {map_file_path} (Entries: {len(reverse_map)})...")
    with open(map_file_path, 'w', encoding='utf-8') as f:
        json.dump(reverse_map, f, indent=2, ensure_ascii=False)
        
    print(f"\nDone. Processed {total_emails} emails.")

if __name__ == "__main__":
    anonymize_dataset()
