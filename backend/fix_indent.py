with open("main.py", "r", encoding="utf-8") as f:
    content = f.read()

new_block = '''def call_model(state: AgentState):
    system_msg = SystemMessage(content="You are a helpful CRM assistant for pharmaceutical sales reps. When calling tools, always provide clean, well-formatted arguments. For interaction_id, always use it as a plain number in quotes like '1'. Be precise and call one tool at a time. IMPORTANT: After a tool returns a result, always show the full, actual result data to the user in your final response. Never reply with vague confirmations like 'done' or 'finished' - always include the real details (dates, notes, IDs, sentiment, etc.) from the tool output.")
    messages = [system_msg] + state["messages"]'''

import re
pattern = re.compile(r'def call_model\(state: AgentState\):\n.*?\n.*?\n', re.MULTILINE)
content = pattern.sub(new_block + "\n", content, count=1)

with open("main.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Fixed main.py successfully!")