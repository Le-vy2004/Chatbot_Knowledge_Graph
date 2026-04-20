#!/usr/bin/env python
"""
Comprehensive Test and Evaluation Script
Tests Vietnamese History QA System with detailed scoring
"""

import sys
from pathlib import Path
import json
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core import (
    KGBuilder, NLPParser, QueryEngine, AnswerGenerator, HybridRetriever,
    KGQAChatbot, setup_logger
)

logger = setup_logger(__name__)

# ============ TEST DATA ============
# Questions grouped by type for better evaluation
TEST_SUITES = {
    "duration": [
        "Điện Biên Phủ bao nhiêu ngày đêm?",
        "Chiến tranh chống Pháp kéo dài bao lâu?",
        "Chiến tranh Việt Nam bao lâu?",
    ],
    "year": [
        "Chiến tranh chống Mỹ diễn ra vào năm nào?",
        "Nhà Lý thành lập năm nào?",
        "Hồ Chí Minh tuyên bố độc lập khi nào?",
        "Trận Bạch Đằng 938 xảy ra năm nào?",
    ],
    "who": [
        "Trần Hưng Đạo là ai?",
        "Võ Nguyên Giáp là ai?",
        "Ngô Quyền là ai?",
    ],
    "location": [
        "Trận Điện Biên Phủ xảy ra ở đâu?",
        "Trận Bạch Đằng 1288 xảy ra ở đâu?",
    ],
    "other": [
        "Nguyễn Ánh thống nhất đất nước năm nào?",
        "Thăng Long là thủ đô của nhà nào?",
        "Võ Nguyên Giáp chỉ huy chiến thắng nào?",
    ],
}

# Expected answers (golden standard for evaluation)
EXPECTED_ANSWERS = {
    "Điện Biên Phủ bao nhiêu ngày đêm?": {
        "keywords": ["56", "ngày", "đêm"],
        "ideal": "56 ngày 56 đêm",
        "type": "duration"
    },
    "Chiến tranh chống Mỹ diễn ra vào năm nào?": {
        "keywords": ["1955", "1975", "20 năm"],
        "ideal": "Từ 1955 đến 1975",
        "type": "year"
    },
    "Chiến tranh chống Pháp kéo dài bao lâu?": {
        "keywords": ["9", "năm", "1946", "1954"],
        "ideal": "9 năm (1946-1954)",
        "type": "duration"
    },
    "Nhà Lý thành lập năm nào?": {
        "keywords": ["1009"],
        "ideal": "1009",
        "type": "year"
    },
    "Hồ Chí Minh tuyên bố độc lập khi nào?": {
        "keywords": ["2/9/1945", "1945", "9/2"],
        "ideal": "2/9/1945",
        "type": "year"
    },
    "Trần Hưng Đạo là ai?": {
        "keywords": ["tướng", "anh hùng", "Bạch Đằng", "Nguyên Mông"],
        "ideal": "Tướng anh hùng chống Nguyên Mông",
        "type": "who"
    },
    "Trận Bạch Đằng 938 xảy ra năm nào?": {
        "keywords": ["938"],
        "ideal": "938",
        "type": "year"
    },
}

# ============ EVALUATION METRICS ============
def calculate_relevance_score(answer: str, expected: dict) -> float:
    """Calculate how relevant the answer is (0.0 - 1.0)"""
    if not answer:
        return 0.0
    
    answer_lower = answer.lower()
    keywords = expected.get("keywords", [])
    
    if not keywords:
        return 0.5
    
    found_keywords = sum(1 for kw in keywords if kw.lower() in answer_lower)
    return found_keywords / len(keywords)

def calculate_conciseness_score(answer: str) -> float:
    """Calculate conciseness (shorter is better, but not too short)"""
    word_count = len(answer.split())
    
    if word_count < 3:
        return 0.3  # Too short, incomplete
    elif word_count <= 10:
        return 1.0  # Perfect range
    elif word_count <= 20:
        return 0.7  # Acceptable
    elif word_count <= 50:
        return 0.4  # Verbose
    else:
        return 0.1  # Too verbose

def calculate_overall_score(answer: str, expected: dict) -> float:
    """Calculate overall quality score (0.0 - 1.0)"""
    if not answer or answer == "Không có thông tin.":
        return 0.0
    
    relevance = calculate_relevance_score(answer, expected)
    conciseness = calculate_conciseness_score(answer)
    
    # Weighted average
    overall = relevance * 0.6 + conciseness * 0.4
    return overall

# ============ PRINT UTILITIES ============
def print_header(text):
    print("\n" + "="*90)
    print(f"  {text}")
    print("="*90)

def print_section(text):
    print(f"\n{'─'*90}")
    print(f"  {text}")
    print(f"{'─'*90}")

def print_test_result(question, answer, confidence, score):
    print(f"\n❓ Question: {question}")
    print(f"💬 Answer: {answer}")
    print(f"📊 Confidence: {confidence:.1%}")
    print(f"⭐ Score: {score:.2f}/1.00")

# ============ MAIN TEST FUNCTION ============
def main():
    print_header("🧪 VIETNAMESE HISTORY QA SYSTEM - COMPREHENSIVE TEST & EVALUATION")
    print(f"\nTest started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize components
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

    # Run all test suites
    all_results = []
    all_scores = []
    suite_stats = {}

    for suite_name, questions in TEST_SUITES.items():
        print_section(f"Test Suite: {suite_name.upper()}")
        
        suite_results = []
        suite_scores = []
        
        for idx, question in enumerate(questions, 1):
            print(f"\n[{suite_name.upper()} Test {idx}/{len(questions)}]")
            
            try:
                # Get answer
                response = chatbot.answer_question(question)
                answer = response.get('answer', 'No answer')
                confidence = response.get('confidence', 0.0)
                
                # Calculate score
                expected = EXPECTED_ANSWERS.get(question, {
                    "keywords": [],
                    "ideal": "",
                    "type": suite_name
                })
                score = calculate_overall_score(answer, expected)
                
                print_test_result(question, answer, confidence, score)
                
                result = {
                    'suite': suite_name,
                    'question': question,
                    'answer': answer,
                    'confidence': confidence,
                    'score': score,
                    'status': 'OK'
                }
                
                all_results.append(result)
                suite_results.append(result)
                all_scores.append(score)
                suite_scores.append(score)
                
            except Exception as e:
                print(f"❌ Error: {e}")
                result = {
                    'suite': suite_name,
                    'question': question,
                    'answer': str(e),
                    'confidence': 0.0,
                    'score': 0.0,
                    'status': 'ERROR'
                }
                all_results.append(result)
                suite_results.append(result)
        
        # Suite summary
        suite_avg_score = sum(s['score'] for s in suite_results) / len(suite_results) if suite_results else 0
        suite_passed = sum(1 for s in suite_results if s['score'] >= 0.6)
        suite_stats[suite_name] = {
            'total': len(questions),
            'passed': suite_passed,
            'avg_score': suite_avg_score
        }

    # ============ SUMMARY & STATISTICS ============
    print_header("📈 TEST SUMMARY & STATISTICS")
    
    # Overall stats
    if all_scores:
        avg_score = sum(all_scores) / len(all_scores)
        total_questions = len(all_results)
        passed_count = sum(1 for s in all_scores if s >= 0.6)
        excellent_count = sum(1 for s in all_scores if s >= 0.8)
        
        print(f"\n📊 Overall Results:")
        print(f"   • Total Questions: {total_questions}")
        print(f"   • Average Score: {avg_score:.2f}/1.00 ({avg_score*100:.1f}%)")
        print(f"   • Passed (≥0.6): {passed_count}/{total_questions} ({passed_count*100/total_questions:.1f}%)")
        print(f"   • Excellent (≥0.8): {excellent_count}/{total_questions} ({excellent_count*100/total_questions:.1f}%)")
    
    # Suite breakdown
    print(f"\n📋 Results by Test Suite:")
    for suite_name, stats in suite_stats.items():
        passed_pct = stats['passed'] * 100 / stats['total'] if stats['total'] > 0 else 0
        print(f"   • {suite_name.upper():12} - Avg Score: {stats['avg_score']:.2f}, Passed: {stats['passed']}/{stats['total']} ({passed_pct:.0f}%)")
    
    # Detailed results
    print_section("DETAILED RESULTS")
    
    for suite_name in TEST_SUITES.keys():
        suite_results = [r for r in all_results if r['suite'] == suite_name]
        if suite_results:
            print(f"\n{suite_name.upper()}:")
            for r in suite_results:
                status_icon = "✅" if r['score'] >= 0.6 else "❌"
                print(f"  {status_icon} [{r['score']:.2f}] {r['question']}")
                print(f"     → {r['answer'][:100]}{'...' if len(r['answer']) > 100 else ''}")
    
    # Save results to JSON
    output_file = Path(__file__).parent / "test_results.json"
    results_data = {
        "timestamp": datetime.now().isoformat(),
        "overall_stats": {
            "total_questions": len(all_results),
            "avg_score": sum(all_scores) / len(all_scores) if all_scores else 0,
            "passed_count": sum(1 for s in all_scores if s >= 0.6),
            "excellent_count": sum(1 for s in all_scores if s >= 0.8),
        },
        "suite_stats": suite_stats,
        "results": all_results
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results_data, f, ensure_ascii=False, indent=2)
    print(f"\n✅ Results saved to: {output_file}")
    
    # Final recommendation
    print_header("🎯 RECOMMENDATION")
    if avg_score >= 0.75:
        print("✅ System is performing well! Most questions are answered correctly.")
    elif avg_score >= 0.6:
        print("⚠️  System is acceptable but needs improvement. Focus on:")
        print("   - Improving answer generation for duration/year questions")
        print("   - Enhancing KG with more detailed information")
    else:
        print("❌ System needs significant improvement. Consider:")
        print("   - Adding more complete data to the KG")
        print("   - Using LangChain for better prompt engineering")
        print("   - Testing with Ollama for local LLM")
    
    print(f"\nTest completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

if __name__ == "__main__":
    main()
