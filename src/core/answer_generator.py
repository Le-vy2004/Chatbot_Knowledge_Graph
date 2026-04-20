"""
Answer Generator Module
Generates natural language answers from KG results using LLM
Dynamically enriches answers with Wikipedia data
"""

import logging
from typing import List, Dict, Optional
from .config import (
    GROQ_API_KEY, GROQ_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS,
    USE_OLLAMA_FALLBACK, OLLAMA_MODEL, OLLAMA_BASE_URL
)
from .logger_setup import setup_logger
from ..utils.wiki_search import get_searcher

logger = setup_logger(__name__)

try:
    from groq import Groq
    HAS_GROQ = True
    logger.info("✅ Groq client available")
except ImportError:
    logger.warning("groq library not installed")
    HAS_GROQ = False

try:
    import ollama
    HAS_OLLAMA = True
    logger.info("✅ Ollama available")
except ImportError:
    logger.warning("ollama library not installed")
    HAS_OLLAMA = False


class AnswerGenerator:
    """Generates natural language answers from KG results"""

    def __init__(self):
        self.groq_client = None
        self.use_groq = HAS_GROQ and GROQ_API_KEY != "YOUR_GROQ_API_KEY"
        self.use_ollama = USE_OLLAMA_FALLBACK and HAS_OLLAMA
        
        if self.use_groq:
            try:
                self.groq_client = Groq(api_key=GROQ_API_KEY)
                logger.info("✅ Groq client initialized successfully")
            except Exception as e:
                logger.warning(f"Groq initialization failed: {e}. Falling back to template generation.")
                self.use_groq = False

        logger.info(f"Answer Generator initialized (Groq: {self.use_groq}, Ollama: {self.use_ollama})")

    def generate_with_groq(self, question: str, kg_results: List[str]) -> str:
        facts = "\n".join(kg_results)
        
        # Detect question type to tailor response
        question_lower = question.lower()
        
        # Special handling for different question types
        if "bao nhiêu ngày" in question_lower or "bao nhiêu đêm" in question_lower or "bao lâu" in question_lower:
            prompt = f"""Chuyên gia Lịch sử Việt Nam. Câu hỏi hỏi về THỜI GIAN/THỜI LỰC.
CHỈ TRẢ LỜI CÂU HỎI NGẮN GỌN - 1 câu, chỉ nêu con số ngày/đêm/năm cần thiết.
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""
        elif "năm nào" in question_lower or "diễn ra năm" in question_lower or "khi nào" in question_lower:
            prompt = f"""Chuyên gia Lịch sử Việt Nam. Câu hỏi hỏi về NĂM/THỜI GIAN.
CHỈ TRẢ LỜI CÂU HỎI NGẮN GỌN - 1 câu, nêu năm (và khoảng thời gian nếu cần).
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""
        elif "tên khai sinh" in question_lower or "tên gọi" in question_lower or "sinh ra" in question_lower or "tên thật" in question_lower:
            prompt = f"""Chuyên gia Lịch sử Việt Nam. Câu hỏi hỏi về TÊN/DANH XƯNG.
TRẢ LỜI 1 câu, chỉ nêu tên chính xác.
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng hay kiến thức ngoài.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""
        elif "ai là" in question_lower or "ai" in question_lower and ("là" in question_lower or "được" in question_lower):
            prompt = f"""Chuyên gia Lịch sử Việt Nam. Câu hỏi hỏi về NHÂN VẬT/NHÂN DANH.
TRẢ LỜI CÓ CÁC THÔNG TIN QUAN TRỌNG - tên, vai trò, thành tích.
CHỈ 1-2 câu, không giải thích dài dòng.
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""
        elif "ở đâu" in question_lower or "địa điểm" in question_lower or "nơi nào" in question_lower:
            prompt = f"""Chuyên gia Lịch sử Việt Nam. Câu hỏi hỏi về VỊ TRÍ/ĐỊA ĐIỂM.
CHỈ TRẢ LỜI CÂU HỎI - 1 câu, nêu địa điểm cụ thể.
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""
        else:
            # Default style
            is_short_question = len(question.split()) <= 10
            answer_style = "NGẮN GỌN (1-2 câu)" if is_short_question else "ĐỦ CHI TIẾT (2-3 câu)"
            prompt = f"""Chuyên gia Lịch sử Việt Nam. Trả lời {answer_style}.
CHỈ TRẢ LỜI CÂU HỎI, không lấy toàn bộ thông tin.
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng hay kiến thức ngoài.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""

        try:
            response = self.groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=LLM_TEMPERATURE,
                max_tokens=LLM_MAX_TOKENS
            )
            answer = response.choices[0].message.content
            logger.info("Answer generated with Groq")
            return answer
        except Exception as e:
            logger.error(f"Groq generation error: {e}")
            return self.generate_with_template(question, kg_results)

    def generate_with_ollama(self, question: str, kg_results: List[str]) -> str:
        facts = "\n".join(kg_results)
        
        # Determine if short answer is needed
        is_short_question = len(question.split()) <= 10
        answer_style = "NGẮN GỌN (1-2 câu)" if is_short_question else "ĐỦ CHI TIẾT (2-3 câu)"

        prompt = f"""Chuyên gia Lịch sử Việt Nam. Trả lời {answer_style}.
CHỈ TRẢ LỜI CÂU HỎI, không lấy toàn bộ thông tin.
QUAN TRỌNG: CHỈ dùng thông tin được cung cấp. KHÔNG dùng kiến thức riêng hay kiến thức ngoài.

Thông tin:
{facts}

Câu hỏi: {question}

Trả lời:"""

        try:
            response = ollama.generate(
                model=OLLAMA_MODEL,
                prompt=prompt,
                stream=False,
            )
            answer = response.get("response", "").strip()
            logger.info(f"Answer generated with Ollama ({OLLAMA_MODEL})")
            return answer
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            return self.generate_with_template(question, kg_results)

    def generate_with_template(self, question: str, kg_results: List[str]) -> str:
        if not kg_results or kg_results == ["Không tìm thấy thông tin."]:
            return "Không có thông tin."

        facts = kg_results[0] if kg_results else ""
        question_lower = question.lower()
        import re

        # AGGRESSIVE CLEANUP
        if "Từ Wikipedia:" in facts:
            facts = facts.replace("Từ Wikipedia: ", "").strip()
        
        # ======== BATTLES/PARTICIPATED QUESTIONS - LIST BATTLES ========
        if "trận đánh" in question_lower or "các trận" in question_lower or "battles of" in question_lower or "participatedIn" in question_lower or "foughtIn" in question_lower:
            # Collect all battle names from results
            battle_names = []
            for result in kg_results:
                # Extract battle names - they're typically proper nouns
                if any(keyword in result for keyword in ["Trận", "trận", "Chiến", "chiến", "Cuộc"]):
                    # Clean up and extract battle name
                    clean_name = result.split('\n')[0].strip() if '\n' in result else result.strip()
                    if len(clean_name) > 5 and len(clean_name) < 150:
                        battle_names.append(clean_name)
            
            if battle_names:
                # Remove duplicates and join
                unique_battles = list(dict.fromkeys(battle_names))
                if len(unique_battles) > 1:
                    return "; ".join(unique_battles[:5])  # Return top 5 battles
                else:
                    return unique_battles[0]
            
            # Fallback: return truncated first result
            return facts[:100] if len(facts) > 100 else facts

        # ======== DURATION QUESTIONS ========
        if "bao lâu" in question_lower or "bao nhiêu ngày" in question_lower or "bao nhiêu đêm" in question_lower or "kéo dài" in question_lower or "ngày đêm" in question_lower:
            # Search ALL results for "X ngày Y đêm" or "X năm Y-Z" patterns
            for result in kg_results:
                duration_match = re.search(r'(\d+)\s*ngày\s+(\d+)\s*đêm', result)
                if duration_match:
                    days, nights = duration_match.groups()
                    return f"{days} ngày {nights} đêm"
                
                # Also check for year-based durations
                year_duration = re.search(r'(\d+)\s*năm.*?(\d{4})-(\d{4})', result)
                if year_duration:
                    years, start, end = year_duration.groups()
                    return f"Cuộc kháng chiến chống {('thực dân Pháp' if '1946' in start or '1954' in end else 'đế quốc Mỹ')} ({start}-{end})"
                
                # Try simpler year range
                year_range = re.search(r'(\d{4})-(\d{4})', result)
                if year_range:
                    start, end = year_range.groups()
                    return f"Từ năm {start} đến năm {end}"
            
            # Fallback
            if len(facts) > 150:
                facts = facts[:150]
            return facts
        
        # ======== YEAR/DATE QUESTIONS - EXTRACT ONLY YEAR ========
        elif "năm nào" in question_lower or ("năm" in question_lower and ("diễn ra" in question_lower or "xảy ra" in question_lower or "khi" in question_lower or "thành lập" in question_lower)):
            # Search ALL results for year ranges or single years
            for result in kg_results:
                # Priority 1: year ranges like "1955-1975" (no spaces)
                year_range_match = re.search(r'^(\d{4})-(\d{4})$', result.strip())
                if year_range_match:
                    start, end = year_range_match.groups()
                    return f"Từ năm {start} đến năm {end}"
                
                # Priority 2: year ranges with text like "1946-1954"
                year_range_text = re.search(r'(\d{4})\s*-\s*(\d{4})', result)
                if year_range_text:
                    start, end = year_range_text.groups()
                    return f"Từ năm {start} đến năm {end}"
                
                # Priority 3: single year match - but only if it's not part of a birth/death date
                # Avoid "19 tháng 5 năm 1890" pattern by checking context
                single_year = re.search(r'thành lập.*?năm\s+(\d{4})|year.*?(\d{4})|năm\s+(\d{4})\s*(?:[,;.]|$)', result, re.IGNORECASE)
                if single_year:
                    year = next((g for g in single_year.groups() if g), None)
                    if year:
                        return f"Năm {year}"
            
            # Fallback: just extract first 4-digit year found
            years = re.findall(r'\d{4}', facts)
            if years:
                return f"Năm {years[0]}"
            
            # Last resort: truncate and return
            return facts[:60] if len(facts) > 60 else facts

        # ======== LOCATION QUESTIONS ========
        elif "ở đâu" in question_lower or "địa điểm" in question_lower or "nơi" in question_lower:
            # Extract location patterns
            for result in kg_results:
                patterns = [
                    r'Địa điểm[:\s]*([^\n,]+)',
                    r'sông\s+(\w+)',
                    r'([^,\n]+),\s*(Việt Nam|Vietnam)',
                ]
                for pattern in patterns:
                    match = re.search(pattern, result, re.IGNORECASE)
                    if match:
                        location = match.group(1) if len(match.groups()) > 0 else match.group(0)
                        return location.strip()[:80]
            
            # Fallback
            first_sent = facts.split('.')[0] if '.' in facts else facts[:80]
            return first_sent[:80]

        # ======== WHO/PERSON QUESTIONS ========
        elif "là ai" in question_lower or ("ai" in question_lower and ("là" in question_lower or "được" in question_lower)):
            # Check if asking for birth name specifically
            if "tên khai sinh" in question_lower or "tên thật" in question_lower or "tên gốc" in question_lower:
                # Look for birth_name in ALL results
                for result in kg_results:
                    # Birth name should be a simple name, not a long description
                    if len(result) < 50 and any(char.isupper() for char in result):
                        # This looks like a person's name
                        return result.strip()
                # Fallback: look for any capitalized phrase that looks like a name
                name_match = re.search(r'(?:là|being|is|:\s*)([A-ZƠ][a-zơư\s]+(?:[A-ZƠ][a-zơư]+)*)', kg_results[0])
                if name_match:
                    return name_match.group(1).strip()
            
            # Try to extract just the key descriptor
            for result in kg_results:
                # Extract text before "là" or with roles
                match = re.search(r'([^,.\n]+?)\s*(?:\(|là|được|,|\n)', result)
                if match:
                    desc = match.group(1).strip()
                    if len(desc) > 15 and any(role in desc for role in ['tướng', 'vua', 'hoàng', 'anh hùng', 'lãnh đạo']):
                        return desc[:100]
            
            # Fallback: first sentence with person descriptors
            sentences = facts.split('.')
            for sent in sentences:
                if any(role in sent.lower() for role in ['tướng', 'vua', 'hoàng', 'anh hùng', 'nhà', 'lãnh đạo']):
                    return sent.strip()[:100] if len(sent.strip()) > 15 else None
            
            return facts[:100] if facts else "Không rõ"

        # ======== DEFAULT ========
        else:
            # Extract first sentence max 100 chars
            first_sent = facts.split('.')[0] if '.' in facts else facts
            return first_sent[:100] if len(first_sent) > 15 else facts[:100]

    def enrich_with_wikipedia(self, question: str, kg_results: List[str]) -> List[str]:
        """
        Enrich KG results with Wikipedia - BUT ONLY IF RESULTS ARE EMPTY OR VERY SHORT
        Don't replace good KG results with Wikipedia text.
        """
        # If we have good results, ALWAYS use them first (don't replace with Wikipedia)
        if kg_results and kg_results != ["Không tìm thấy thông tin."]:
            best_result = kg_results[0]
            
            # Always truncate and return KG results, don't replace with Wikipedia
            if len(best_result) > 120:
                # Aggressive truncation for long results
                sentences = best_result.split('.')
                if sentences:
                    truncated = sentences[0].strip()
                    if len(truncated) > 100:
                        truncated = truncated[:100].rsplit(' ', 1)[0]
                    return [truncated] if len(truncated) > 15 else [best_result[:80]]
                else:
                    return [best_result[:100]]
            elif len(best_result) < 25:
                # Only enrich if VERY short
                logger.info(f"Result too short ({len(best_result)} chars), might need Wikipedia enrichment...")
                # Fall through to Wikipedia search
            else:
                # Good length, just return truncated
                if len(best_result) > 100:
                    truncated = best_result[:100].rsplit(' ', 1)[0]
                    return [truncated]
                return kg_results
        
        # Only search Wikipedia if KG returned nothing or very short results
        logger.info(f"Searching Wikipedia for enrichment: {question}")
        
        entities = self._extract_entities(question)
        enriched = []
        
        for entity in entities[:2]:
            wiki_searcher = get_searcher()
            facts = wiki_searcher.get_entity_facts(entity)
            
            if facts.get("found"):
                summary = facts.get("summary", "")
                if summary:
                    # Extract ONLY FIRST SENTENCE (max 80 chars)
                    first_sentence = summary.split('.')[0] if '.' in summary else summary
                    if len(first_sentence) > 80:
                        first_sentence = first_sentence[:80].rsplit(' ', 1)[0]
                    
                    if len(first_sentence) > 15:
                        enriched.append(first_sentence)
        
        return enriched if enriched else ["Không có thông tin."]
    
    def _enrich_short_results(self, question: str, kg_results: List[str]) -> List[str]:
        """Add Wikipedia context to short KG results - but keep it concise (max 80 chars)"""
        entities = self._extract_entities(question)
        wiki_searcher = get_searcher()
        
        for entity in entities[:1]:  # Only first entity
            facts = wiki_searcher.get_entity_facts(entity)
            if facts.get("found"):
                wiki_summary = facts.get("summary", "")
                if wiki_summary and len(wiki_summary) > 20:
                    # Take ONLY FIRST SENTENCE (max 80 chars)
                    first_sent = wiki_summary.split('.')[0] if '.' in wiki_summary else wiki_summary[:70]
                    if len(first_sent) > 80:
                        first_sent = first_sent[:80].rsplit(' ', 1)[0]
                    if len(first_sent) > 15:
                        kg_results = [first_sent]
        
        return kg_results
    
    def _extract_entities(self, question: str) -> List[str]:
        """
        Extract entities from question - multi-word entities FIRST!
        Matches longer phrases before single words to avoid partial matching.
        E.g., "Bình Ngô Đại Cáo" matched as 1 entity, not 3 separate words.
        """
        entities = []
        question_lower = question.lower()
        
        # Multi-word entities (documents, complex names, events)
        historical_docs = [
            "Bình Ngô Đại Cáo", "Thiên Chương Lục", "Quốc Âm Thi Tập",
            "Khởi nghĩa Lam Sơn", "Khởi nghĩa Hai Bà Trưng"
        ]
        
        # Historical figures (including multi-word names)
        figures = [
            "Phan Văn Giót", "Phan Đình Giót", "Quang Trung",  # Multi-word names first
            "Ngô Quyền", "Triệu Vũ", "Hai Bà Trưng", "Lý Thái Tổ", "Trần Hưng Đạo",
            "Lê Lợi", "Nguyễn Huệ", "Hồ Chí Minh", "Võ Nguyên Giáp",
            "Nguyễn Ánh", "Tây Sơn", "Đinh Bộ Lĩnh", "Nguyễn Nhạc", "Nguyễn Lữ"
        ]
        
        # Battles (many are multi-word)
        battles = [
            "Trận Bạch Đằng", "Trận Ngọc Hồi - Đống Đa", "Chi Lăng - Xương Giang",
            "Bạch Đằng", "Ngọc Hồi", "Đống Đa", "Điện Biên Phủ", "Tết Mậu Thân"
        ]
        
        # Dynasties
        dynasties = [
            "Nhà Ngô", "Nhà Đinh", "Nhà Lý", "Nhà Trần", "Nhà Hồ", "Nhà Hậu Lê",
            "Nhà Tây Sơn", "Nhà Nguyễn"
        ]
        
        # Sort ALL entities by length DESCENDING - match longest first!
        # This ensures "Bình Ngô Đại Cáo" is matched before "Bình" alone
        all_entities = historical_docs + figures + battles + dynasties
        all_entities_sorted = sorted(set(all_entities), key=len, reverse=True)
        
        # Find matching entities (case-insensitive)
        for entity in all_entities_sorted:
            if entity.lower() in question_lower:
                entities.append(entity)
                if len(entities) >= 5:  # Limit to 5 max
                    break
        
        # If nothing found, search for question itself
        if not entities:
            entities.append(question)
        
        return entities[:5]  # Return top 5 entities

    def generate_answer(self, question: str, kg_results: List[str], use_wiki: bool = True) -> str:
        """
        Generate answer with optional Wikipedia enrichment
        
        Args:
            question: User's question
            kg_results: Results from Knowledge Graph
            use_wiki: Whether to enrich with Wikipedia (default: True)
            
        Returns:
            Generated answer string
        """
        # Skip Wikipedia enrichment for battle queries and war year queries
        question_lower = question.lower()
        is_battle_query = any(keyword in question_lower for keyword in ["trận đánh", "các trận", "battles of", "chiến thắng", "cuộc chiến"])
        is_war_year_query = any(keyword in question_lower for keyword in ["chiến tranh", "kháng chiến"]) and any(keyword in question_lower for keyword in ["năm nào", "năm", "diễn ra"])
        
        # Skip enrichment for battle and war year queries (we want exact data, not biography)
        if use_wiki and not is_battle_query and not is_war_year_query:
            kg_results = self.enrich_with_wikipedia(question, kg_results)
        
        if self.use_groq and self.groq_client:
            return self.generate_with_groq(question, kg_results)
        elif self.use_ollama:
            return self.generate_with_ollama(question, kg_results)
        else:
            logger.info("Using template-based answer generation")
            return self.generate_with_template(question, kg_results)

    def batch_generate(self, questions: List[Dict]) -> List[Dict]:
        results = []
        for item in questions:
            answer = self.generate_answer(item["question"], item["kg_results"], use_wiki=True)
            results.append({
                "question": item["question"],
                "kg_results": item["kg_results"],
                "answer": answer
            })
        logger.info(f"Generated answers for {len(results)} questions")
        return results

    def __repr__(self) -> str:
        return f"AnswerGenerator(groq={self.use_groq}, ollama={self.use_ollama})"
