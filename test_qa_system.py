#!/usr/bin/env python
"""
Test script for Vietnamese History QA System
Tests 10 key Vietnamese history questions
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core import (
    KGBuilder, NLPParser, QueryEngine, AnswerGenerator, HybridRetriever,
    KGQAChatbot, setup_logger
)

logger = setup_logger(__name__)

# Test questions
TEST_QUESTIONS = [
    "Điện Biên Phủ bao nhiêu ngày đêm?",  # Duration question - should answer: 56 ngày 56 đêm
    "Chiến tranh Việt Nam diễn ra năm nào?",  # War year - should answer: 1955-1975
    "Trần Hưng Đạo là ai?",  # Who question - famous general
    "Nhà Lý thành lập năm nào?",  # Dynasty founding year - 1009
    "Trận Bạch Đằng 1288 xảy ra ở đâu?",  # Battle location
    "Hồ Chí Minh tuyên bố độc lập khi nào?",  # Independence day - 2/9/1945
    "Võ Nguyên Giáp chỉ huy chiến thắng nào?",  # Famous victory - Điện Biên Phủ
    "Chiến tranh chống Pháp kéo dài bao lâu?",  # War duration - 9 năm (1946-1954)
    "Thăng Long là thủ đô của nhà nào?",  # Capital question
    "Nguyễn Ánh thống nhất đất nước năm nào?",  # Year - 1802
]

def print_header(text):
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80)

def print_test_result(question, answer, confidence):
    print(f"\n❓ Question: {question}")
    print(f"💬 Answer: {answer}")
    print(f"📊 Confidence: {confidence:.1%}")
    print("-" * 80)

def main():
    print_header("🧪 Vietnamese History QA System - Test Suite")
    
    print("\n🔄 Initializing components...")
    try:
        kg_builder = KGBuilder(load_from_file=True)
        nlp_parser = NLPParser()
        query_engine = QueryEngine(kg_builder)
        answer_generator = AnswerGenerator()
        retriever = HybridRetriever(kg_builder, query_engine)
        chatbot = KGQAChatbot(
            kg_builder=kg_builder,
            nlp_parser=nlp_parser,
            query_engine=query_engine,
            answer_generator=answer_generator,
            retriever=retriever
        )
        print("✅ All components initialized!")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return

    stats = chatbot.get_stats()
    print(f"\n📊 System Stats:")
    print(f"   • Knowledge Base: {stats['kg_triples']} triples")
    print(f"   • Cache: {stats['cache_size']} responses")

    # Run tests
    print_header("Running Tests")
    
    results = []
    for idx, question in enumerate(TEST_QUESTIONS, 1):
        print(f"\n[Test {idx}/{len(TEST_QUESTIONS)}]")
        try:
            response = chatbot.answer_question(question)
            answer = response.get('answer', 'No answer')
            confidence = response.get('confidence', 0.0)
            
            print_test_result(question, answer, confidence)
            
            results.append({
                'question': question,
                'answer': answer,
                'confidence': confidence,
                'status': 'OK'
            })
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append({
                'question': question,
                'answer': str(e),
                'confidence': 0.0,
                'status': 'ERROR'
            })
    
    # Summary
    print_header("📈 Test Summary")
    
    ok_count = sum(1 for r in results if r['status'] == 'OK')
    error_count = sum(1 for r in results if r['status'] == 'ERROR')
    avg_confidence = sum(r['confidence'] for r in results) / len(results) if results else 0
    
    print(f"\n✅ Successful: {ok_count}/{len(TEST_QUESTIONS)}")
    print(f"❌ Errors: {error_count}/{len(TEST_QUESTIONS)}")
    print(f"📊 Average Confidence: {avg_confidence:.1%}")
    
    print("\n📋 Detailed Results:")
    for i, result in enumerate(results, 1):
        status_icon = "✅" if result['status'] == 'OK' else "❌"
        print(f"\n{i}. {status_icon} {result['question']}")
        print(f"   Answer: {result['answer'][:100]}...")
        print(f"   Confidence: {result['confidence']:.1%}")

if __name__ == "__main__":
    main()
