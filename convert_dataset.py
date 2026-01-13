
import json
import re
import os

def parse_data(file_path):
    print(f"Reading {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f]

    conversations = []
    current_conversation = []
    
    # Heuristics
    # ID is usually short, alphanumeric.
    # We'll treat the lines with "Rating" block as end of conversation separators.
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Skip empty lines
        if not line:
            i += 1
            continue

        # Check for End of Conversation / Separator blocks
        # "Rating", "Please rate...", links, specific headers
        if (line == "Rating" or 
            "Please rate the conversation" in line or 
            "chat.bevatel.com/survey" in line or
            "Conversation Transcript" in line or 
            line.startswith("To: ") or
            "bevatel.com Mail" in line):
            
            # If we have accumulated messages, save them as a conversation
            if current_conversation:
                conversations.append(current_conversation)
                current_conversation = []
            
            i += 1
            continue
            
        # Check for System/Bot messages we might want to exclude?
        # The prompt says "include the user and contact only".
        # 🤖 usually denotes bot.
        if "🤖" in line:
            # Skip bot line? Or treat as User (Agent)?
            # Usually "User" implies the human agent.
            # But the bot acts as the agent often. 
            # I'll exclude it if strictly "User and Contact". 
            # But often bot messages are part of the flow. 
            # Let's Skip distinct bot warnings like "will be closed in 10 mins".
            i += 1
            continue
            
        # Identify Sender
        # Heuristic: If line is short and looks like an ID (ACC...), it's a Contact.
        # Else it is the Agent (User).
        
        # Check if current line is a Contact ID
        # Contact ID pattern: Alphanumeric, short length, followed by a message line.
        # But wait, lines[i+1] must be the message.
        
        is_contact_id = False
        if len(line) < 20 and re.match(r'^[A-Z0-9]+$', line):
            # Check next line to be sure it's a message
            if i + 1 < len(lines) and lines[i+1]:
                is_contact_id = True
        
        if is_contact_id:
            contact_id = line
            message_text = lines[i+1]
            
            current_conversation.append({
                "role": "contact",
                "sender": contact_id,
                "content": message_text
            })
            i += 2 # Skip ID and Message
        else:
            # It's an Agent (User) message
            # Or it's a system line we missed.
            # Exclude obvious non-message lines
            if line.startswith("From: ") or line.startswith("Date: "):
                i += 1
                continue
                
            # Agent message
            current_conversation.append({
                "role": "user",
                "sender": "Agent", # Implicit
                "content": line
            })
            i += 1
            
    # Add last conversation if exists
    if current_conversation:
        conversations.append(current_conversation)

    # Filter out empty conversations or very short ones (artifacts)?
    conversations = [c for c in conversations if len(c) > 0]
    
    print(f"Found {len(conversations)} conversations.")
    
    output_path = os.path.join(os.path.dirname(file_path), 'data.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(conversations, f, ensure_ascii=False, indent=2)
        
    print(f"Saved to {output_path}")

if __name__ == "__main__":
    parse_data(r'b:\DataSets\data.txt')
