import json
import os

history_file = r'c:\Users\ganap\Desktop\Phishing_Detection_Project\scans_history.json'

try:
    with open(history_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Take lines 1 to 247 (valid JSON objects)
    good_lines = lines[:247]
    
    # The last line in good_lines should be '    },'
    # We need to change it to '    }' or just add ']' after it.
    
    # Let's just join them and close the array.
    content = "".join(good_lines)
    if content.strip().endswith(','):
        content = content.strip()[:-1]  # Remove trailing comma
    
    content += "\n]"
    
    # Verify it's valid JSON
    json.loads(content)
    
    with open(history_file, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully repaired scans_history.json")
except Exception as e:
    print(f"Failed to repair: {e}")
