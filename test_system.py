import sys
sys.path.insert(0, '.')

# Quick test
from src.core.config import GROQ_API_KEY
print("GROQ_API_KEY: " + str(GROQ_API_KEY[:30]))

from src.core import KGBuilder, NLPParser, QueryEngine, AnswerGenerator
print("All imports successful")

# Test initialization
kg_builder = KGBuilder(load_from_file=True)
print("KGBuilder initialized")

nlp_parser = NLPParser()
print("NLPParser initialized")

query_engine = QueryEngine(kg_builder)
print("QueryEngine initialized")

answer_gen = AnswerGenerator()
print("AnswerGenerator initialized (use_groq=" + str(answer_gen.use_groq) + ")")

print("\nSYSTEM READY")
