import sys
sys.path.insert(0, '.')

from src.core import KGBuilder, NLPParser, QueryEngine, AnswerGenerator

kg_builder = KGBuilder(load_from_file=True)
nlp_parser = NLPParser()
query_engine = QueryEngine(kg_builder)
answer_gen = AnswerGenerator()

# Test simple question
question = "Ho Chi Minh"
print("\n" + "="*60)
print("Simple Entity Query Test")
print("="*60)
print("Question: {}".format(question))

# Try to find the entity
entity_uri = query_engine.find_entity_uri("Ho Chi Minh")
print("Entity URI: {}".format(entity_uri))

if entity_uri:
    print("SUCCESS: Found Ho Chi Minh in knowledge graph")
else:
    print("FAILED: Could not find Ho Chi Minh")

print("="*60)
