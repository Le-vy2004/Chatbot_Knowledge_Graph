import sys
sys.path.insert(0, '.')

print('='*80)
print('FINAL SYSTEM TEST - All Components')
print('='*80)

# Import all components
from src.core import KGBuilder, NLPParser, QueryEngine, AnswerGenerator
from src.core.config import GROQ_API_KEY

print('\n1. Configuration:')
groq_key_display = GROQ_API_KEY[:25] + '...' if len(str(GROQ_API_KEY)) > 25 else GROQ_API_KEY
print('   GROQ_API_KEY: ' + groq_key_display)

# Initialize components
print('\n2. Initializing Components:')
kg_builder = KGBuilder(load_from_file=True)
print('   OK KGBuilder initialized')

nlp_parser = NLPParser()
print('   OK NLPParser initialized')

query_engine = QueryEngine(kg_builder)
print('   OK QueryEngine initialized')

answer_gen = AnswerGenerator()
print('   OK AnswerGenerator initialized (use_groq=' + str(answer_gen.use_groq) + ')')

# Test with a sample question
print('\n3. Testing Full Pipeline:')
question = 'ten khai sinh cua bac Ho'
print('   Question: ' + question)

nlp_result = nlp_parser.understand_question(question)
intent = nlp_result.get('intent')
print('   Intent: ' + str(intent))

entities = nlp_result.get('entities', [])
entity_uri = None
for entity_name in entities:
    entity_uri = query_engine.find_entity_uri(entity_name)
    if entity_uri:
        print('   Entity: ' + entity_name + ' -> ' + entity_uri)
        break

if entity_uri:
    sparql_query = query_engine.build_sparql_query(intent, entity_uri)
    kg_results = query_engine.execute_query(sparql_query)
    print('   KG Results: ' + str(kg_results))
    
    answer = answer_gen.generate_answer(question, kg_results, use_wiki=False)
    print('   Answer: ' + str(answer))
    
    print('\nSUCCESS: SYSTEM WORKING')
else:
    print('\nERROR: Entity not found')

print('='*80)
