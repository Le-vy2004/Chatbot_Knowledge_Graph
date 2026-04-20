"""
Configuration module for KGQA System
Centralized settings for KG, LLM, embeddings, and logging
"""

import os
import json
from pathlib import Path

# ============ LOAD ENVIRONMENT VARIABLES ============
try:
    from dotenv import load_dotenv
    # Load .env file from project root
    env_file = Path(__file__).parent.parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
except ImportError:
    pass  # python-dotenv not installed, use system env vars

# ============ PROJECT PATHS ============
PROJECT_ROOT = Path(__file__).parent.parent.parent  # Navigate from src/core to project root
DATA_DIR = PROJECT_ROOT / "data"
MODEL_DIR = PROJECT_ROOT / "models"
LOG_DIR = PROJECT_ROOT / "logs"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

KG_FILE = DATA_DIR / "vn_history_kg.ttl"
CACHE_FILE = DATA_DIR / "cache.pkl"
EMBEDDINGS_FILE = MODEL_DIR / "embeddings.pkl"
HISTORY_DATA_FILE = DATA_DIR / "vn_history_data.json"

# ============ KNOWLEDGE GRAPH ============
KG_NAMESPACE = "http://example.org/vn_history/"
KG_FORMAT = "turtle"  # RDF format

def load_history_data():
    """Load history data from JSON file"""
    try:
        with open(HISTORY_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        # Fallback to minimal hardcoded data if file doesn't exist
        return {
            "dynasties": [],
            "heroes": [],
            "battles": [],
            "generals": [],
            "relationships": []
        }

# Load history data
HISTORY_TRIPLES_DATA = load_history_data()

# ============ NLP & EMBEDDINGS ============
EMB_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # Hỗ trợ tiếng Việt
USE_UNDERTHESEA = True  # Tốt nhất cho tiếng Việt
MIN_CONFIDENCE = 0.4  # Threshold cho intent detection

# Intent & Relation Keywords (Tiếng Việt + English)
INTENT_KEYWORDS = {
    "duration": ["bao lâu", "bao nhiêu ngày", "bao nhiêu đêm", "ngày đêm", "kéo dài", "duration", "how long", "lasted"],
    "year": ["năm nào", "năm", "ra đời", "xảy ra năm", "khi nào", "diễn ra", "when", "year", "date"],
    "foundedBy": ["người sáng lập", "vua đầu tiên", "ai sáng lập", "founded by", "thành lập bởi", "ai thành lập"],
    "famousFor": ["nổi tiếng với", "thành tích", "famous for", "chiến thắng", "khác biệt"],
    "battle": ["trận", "chiến thắng", "battle", "cuộc chiến", "chiến dịch"],
    "battles": ["các trận đánh", "các trận chiến", "những trận", "battles of", "các chiến thắng", "cuộc chiến của"],
    "ledBy": ["do ai chỉ huy", "do ai lãnh đạo", "led by", "chỉ huy bởi", "lãnh đạo"],
    "participatedIn": ["tham gia", "participated in", "trận nào", "battle who participated"],
    "capital": ["kinh đô", "thủ đô", "capital"],
    "location": ["ở đâu", "địa điểm", "nơi nào", "where", "location", "at"],
    "who": ["ai", "ai là", "who is", "who was"],
}

# ============ LLM ============
# Groq API (free tier)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY")
GROQ_MODEL = "llama-3.1-8b-instant"  # Fast + free on Groq
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 400

# Fallback: Local LLM (Ollama) settings
USE_OLLAMA_FALLBACK = True
OLLAMA_MODEL = "gemma:2b"  # or "gemma:2b", "phi:latest"
OLLAMA_BASE_URL = "http://localhost:11434"

# ============ LOGGING ============
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOG_DIR / "kgqa.log"

# ============ CACHING ============
USE_CACHE = False  # Tắt cache để lấy kết quả mới
CACHE_TTL = 3600  # seconds

# ============ EVALUATION ============
EVAL_METRICS = ["accuracy", "f1", "response_time"]
TEST_QUESTIONS_FILE = DATA_DIR / "test_questions.json"

# ============ STREAMLIT CONFIG ============
STREAMLIT_THEME = "dark"
STREAMLIT_PAGE_TITLE = "🤖 KGQA - Lịch Sử Việt Nam"
STREAMLIT_LAYOUT = "wide"
