import os
import sys
import re
import json
import glob
from typing import List, Optional
from datetime import datetime

# Add backend to sys.path to allow imports
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = os.path.abspath(os.path.join(current_dir, "../../../backend"))
if backend_root not in sys.path:
    sys.path.append(backend_root)

try:
    from app.schemas.email import Email
except ImportError as e:
    print(f"Error importing Email schema: {e}")
    print(f"sys.path: {sys.path}")
    sys.exit(1)

def parse_single_email_block(block: str) -> Email:
    lines = block.split('\n')
    headers = {}
    body_lines = []
    parsing_headers = True
    
    for line in lines:
        if parsing_headers:
            if not line.strip():
                parsing_headers = False
                continue
            
            # Headers
            if line.startswith('Od: '):
                headers['from'] = line[4:].strip()
            elif line.startswith('Wysłano: '):
                headers['date'] = line[9:].strip()
            elif line.startswith('Do: '):
                headers['to'] = line[4:].strip()
            elif line.startswith('DW: '):
                headers['cc'] = line[4:].strip()
            elif line.startswith('Temat: '):
                headers['topic'] = line[7:].strip()
            else:
                parsing_headers = False
                body_lines.append(line)
        else:
            body_lines.append(line)
            
    # Extract fields
    from_val = headers.get('from', '')
    to_list = [x.strip() for x in headers.get('to', '').split(',')] if headers.get('to') else []
    cc_list = [x.strip() for x in headers.get('cc', '').split(',')] if headers.get('cc') else None
    topic_val = headers.get('topic', '')
    content_val = '\n'.join(body_lines).strip()
    
    # Date parsing
    date_str = headers.get('date', '')
    try:
        # Try format: 2025-03-07 09:15
        date_val = datetime.strptime(date_str, '%Y-%m-%d %H:%M')
    except ValueError:
        try:
            # Try format with seconds: 2025-03-07 09:15:00
            date_val = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            print(f"Warning: Date parse error for '{date_str}', using now().")
            date_val = datetime.now()

    return Email(
        **{
            "from": from_val,
            "to": to_list,
            "date": date_val,
            "CC": cc_list,
            "topic": topic_val,
            "content": content_val
        }
    )

def parse_email_text(text: str) -> List[Email]:
    text = text.strip()
    # Regex to find start indices of "Od: " at start of lines
    email_starts = [m.start() for m in re.finditer(r'(?m)^Od: ', text)]
    
    if not email_starts:
        if text.startswith("Od: "):
             email_starts = [0]
        else:
             return []
             
    blocks = []
    for i in range(len(email_starts)):
        start = email_starts[i]
        end = email_starts[i+1] if i + 1 < len(email_starts) else len(text)
        blocks.append(text[start:end].strip())
        
    emails = []
    for b in blocks:
        try:
            emails.append(parse_single_email_block(b))
        except Exception as e:
            print(f"Error parsing block: {e}")
    return emails

def main():
    # Paths
    project_root = os.path.abspath(os.path.join(current_dir, "../../../"))
    source_dir = os.path.join(project_root, "mail-dataset")
    target_dir = os.path.join(project_root, "parsed_dataset")
    
    # Create target directory
    os.makedirs(target_dir, exist_ok=True)
    print(f"Output directory: {target_dir}")
    
    # Find all txt files
    txt_files = glob.glob(os.path.join(source_dir, "*.txt"))
    print(f"Found {len(txt_files)} text files in {source_dir}")
    
    total_emails = 0
    
    for file_path in txt_files:
        filename = os.path.basename(file_path)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            emails = parse_email_text(content)
            
            if emails:
                # Prepare output filename (replace .txt with .json)
                output_filename = os.path.splitext(filename)[0] + ".json"
                output_path = os.path.join(target_dir, output_filename)
                
                # Convert list of models to list of dicts
                emails_data = [json.loads(e.model_dump_json(by_alias=True)) for e in emails]
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(emails_data, f, indent=2, ensure_ascii=False)
                
                total_emails += len(emails)
                print(f"Parsed {filename}: {len(emails)} emails -> {output_filename}")
            else:
                print(f"Skipped {filename}: No emails found.")
                
        except Exception as e:
            print(f"Error processing file {filename}: {e}")
            
    print(f"\nTotal emails parsed: {total_emails}")

if __name__ == "__main__":
    main()

