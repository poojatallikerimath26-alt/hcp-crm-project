from main import log_interaction, edit_interaction, get_hcp_history, schedule_followup, check_compliance

print("=== Testing log_interaction ===")
print(log_interaction.invoke({"hcp_name": "Dr. Mehta", "interaction_type": "Visit", "notes": "Discussed new diabetes drug, very positive response", "products_discussed": "Diabetrex"}))

print("\n=== Testing get_hcp_history ===")
print(get_hcp_history.invoke({"hcp_name": "Dr. Mehta"}))

print("\n=== Testing edit_interaction ===")
print(edit_interaction.invoke({"interaction_id": "1", "field": "notes", "new_value": "Updated: discussed diabetes drug and follow-up plan"}))

print("\n=== Testing schedule_followup ===")
print(schedule_followup.invoke({"interaction_id": "1", "follow_up_date": "2026-07-20"}))

print("\n=== Testing check_compliance ===")
print(check_compliance.invoke({"notes": "I guarantee this drug will cure your patient completely"}))