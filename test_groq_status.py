import sys
sys.path.insert(0, '.')

from src.core.answer_generator import AnswerGenerator
from src.core.config import GROQ_API_KEY

print("="*80)
print("DEBUG: AnswerGenerator LLM Status")
print("="*80)

answer_gen = AnswerGenerator()
print(f"\nGroq API Key: {GROQ_API_KEY[:20]}..." if GROQ_API_KEY != "YOUR_GROQ_API_KEY" else "NO GROQ KEY")
print(f"use_groq: {answer_gen.use_groq}")
print(f"use_ollama: {answer_gen.use_ollama}")
print(f"groq_client: {answer_gen.groq_client}")

# Test with KG results
kg_results = ["Nguyễn Sinh Cung", "Lãnh tụ cách mạng Việt Nam"]
question = "tên khai sinh của bác Hồ"

print(f"\n\nTesting with KG results:")
print(f"Question: {question}")
print(f"KG Results: {kg_results}")

# Test template (should work)
print(f"\n--- Template Answer ---")
answer_template = answer_gen.generate_with_template(question, kg_results)
print(f"Result: {answer_template}")

# Test Groq (might fail if no key)
if answer_gen.use_groq:
    print(f"\n--- Groq Answer ---")
    answer_groq = answer_gen.generate_with_groq(question, kg_results)
    print(f"Result: {answer_groq}")
else:
    print(f"\n--- Groq Disabled ---")
    print("use_groq = False, will use template")

print("\n" + "="*80)
