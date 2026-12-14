from app.services.gemini_service import generate_answer

question = "How can I configure payment settings?"

context = """
Navigate to Finance > Payment Settings.
Select a supported payment gateway.
Configure the required account details.
Save your settings.
"""

answer = generate_answer(question, context)

print("\nGemini Answer:\n")
print(answer)