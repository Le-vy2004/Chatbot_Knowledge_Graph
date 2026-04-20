#!/usr/bin/env python
"""Quick diagnostic test for Điện Biên Phủ question"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.core import (
    KGBuilder, NLPParser, QueryEngine, setup_logger
)

logger = setup_logger(__name__)

# Initialize
kg_builder = KGBuilder(load_from_file=True)
nlp_parser = NLPParser()
query_engine = QueryEngine(kg_builder)

# Test question
question = "Điện Biên Phủ bao nhiêu ngày đêm?"

print(f"\n{'='*80}")
print(f"Question: {question}")
print(f"{'='*80}")

# Step 1: NLP Understanding
nlp_result = nlp_parser.understand_question(question)
print(f"\n1. NLP UNDERSTANDING:")
print(f"   Intent: {nlp_result['intent']}")
print(f"   Confidence: {nlp_result['intent_confidence']:.2f}")
print(f"   Entities: {nlp_result['entities']}")

# Step 2: Entity Resolution
entities = nlp_result['entities']
entity_uri = None
if entities:
    for entity_name in entities:
        entity_uri = query_engine.find_entity_uri(entity_name)
        if entity_uri:
            print(f"\n2. ENTITY RESOLUTION:")
            print(f"   Entity: {entity_name}")
            print(f"   URI: {entity_uri}")
            break

# Step 3: Build SPARQL Query
intent = nlp_result['intent']
sparql_query = query_engine.build_sparql_query(intent, entity_uri)
if sparql_query:
    print(f"\n3. SPARQL QUERY:")
    print(sparql_query)

# Step 4: Execute Query
if sparql_query:
    results = query_engine.execute_query(sparql_query)
    print(f"\n4. QUERY RESULTS:")
    for i, result in enumerate(results):
        print(f"   [{i}] {result[:100] if len(result) > 100 else result}")

# Step 5: Answer Generation
from src.core import AnswerGenerator, HybridRetriever
answer_generator = AnswerGenerator()
retriever = HybridRetriever(kg_builder, query_engine)

if entity_uri:
    answer = answer_generator.generate_answer(question, results, use_wiki=False)
    print(f"\n5. GENERATED ANSWER:")
    print(f"   {answer}")

print(f"\n{'='*80}\n")
