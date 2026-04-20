import sys
sys.path.insert(0, '.')

from src.core import KGBuilder, NLPParser, QueryEngine, AnswerGenerator
from src.core.config import KG_FILE

print("="*80)
print("FULL PIPELINE TRACE: Birth Name Question")
print("="*80)

kg_builder = KGBuilder(load_from_file=True)
nlp_parser = NLPParser()
query_engine = QueryEngine(kg_builder)
answer_gen = AnswerGenerator()

question = "tên khai sinh của bác Hồ"
print(f"\nQ: {question}\n")

# Step 1: NLP
print("STEP 1: NLP")
nlp_result = nlp_parser.understand_question(question)
intent = nlp_result.get('intent')
entities = nlp_result.get('entities', [])
print(f"  Intent: {intent}")
print(f"  Entities: {entities}")

# Step 2: Entity Resolution
print("\nSTEP 2: Entity Resolution")
entity_uri = None
for entity_name in entities:
    entity_uri = query_engine.find_entity_uri(entity_name)
    print(f"  Looking for: {entity_name} -> {entity_uri}")
    if entity_uri:
        break

# Step 3: SPARQL Query
print("\nSTEP 3: SPARQL Query")
if intent and entity_uri:
    sparql_query = query_engine.build_sparql_query(intent, entity_uri)
    print(f"  Query type: {intent}")
    print(f"  Entity URI: {entity_uri}")
    print(f"  Query (first 200 chars): {str(sparql_query)[:200]}")
    
    # Step 4: Execute Query
    print("\nSTEP 4: KG Execution")
    kg_results = query_engine.execute_query(sparql_query)
    print(f"  Results count: {len(kg_results)}")
    for i, res in enumerate(kg_results):
        print(f"    [{i}] {res[:100]}")
else:
    kg_results = []
    print(f"  FAILED: intent={intent}, entity_uri={entity_uri}")

# Step 5: Answer Generation
print("\nSTEP 5: Answer Generation")
print(f"  use_groq: {answer_gen.use_groq}")
answer = answer_gen.generate_answer(question, kg_results, use_wiki=False)
print(f"  Answer: {answer}")

print("\n" + "="*80)
