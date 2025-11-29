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
    
    for file_path in json_files:
        filename = os.path.basename(file_path)
        print(f"Processing {filename}...")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                emails = json.load(f)
                
            anonymized_emails = []
            
            for email in emails:
                # Collect all text fields to anonymize
                # Fields to anonymize: from, to (list), cc (list), topic, content
                
                # We will accumulate all mappings for this single email into one map
                combined_map = {}
                
                # 1. From
                from_orig = email.get("from", "")
                from_anon, map_from = anonymize(from_orig)
                combined_map.update(map_from)
                
                # 2. To (List)
                to_orig_list = email.get("to", [])
                to_anon_list = []
                if to_orig_list:
                    for recip in to_orig_list:
                        recip_anon, map_recip = anonymize(recip)
                        to_anon_list.append(recip_anon)
                        combined_map.update(map_recip)
                
                # 3. CC (List)
                cc_orig_list = email.get("CC")
                cc_anon_list = None
                if cc_orig_list is not None:
                    cc_anon_list = []
                    for recip in cc_orig_list:
                        recip_anon, map_recip = anonymize(recip)
                        cc_anon_list.append(recip_anon)
                        combined_map.update(map_recip)
                
                # 4. Topic
                topic_orig = email.get("topic", "")
                topic_anon, map_topic = anonymize(topic_orig)
                combined_map.update(map_topic)
                
                # 5. Content
                content_orig = email.get("content", "")
                content_anon, map_content = anonymize(content_orig)
                combined_map.update(map_content)
                
                # Construct new object
                new_email = {
                    "from_anonymized": from_anon,
                    "to_anonymized": to_anon_list,
                    "date": email.get("date"), # Keep date as is
                    "CC_anonymized": cc_anon_list,
                    "topic_anonymized": topic_anon,
                    "content_anonymized": content_anon,
                    "anonymization_map": combined_map
                }
                
                anonymized_emails.append(new_email)
                
            # Save to new file
            output_path = os.path.join(target_dir, filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(anonymized_emails, f, indent=2, ensure_ascii=False)
                
            total_emails += len(anonymized_emails)
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            
    print(f"\nDone. Processed {total_emails} emails.")

if __name__ == "__main__":
    anonymize_dataset()

