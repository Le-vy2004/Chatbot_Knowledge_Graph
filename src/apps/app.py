"""
Streamlit Web Application
Interactive KGQA demo for Vietnamese History Q&A
Run with: streamlit run src/apps/app.py
"""

import streamlit as st
import sys
from pathlib import Path
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent  # Go up to project root
sys.path.insert(0, str(project_root))

from src.core import (
    KGBuilder, NLPParser, QueryEngine, AnswerGenerator, HybridRetriever,
    KGQAChatbot, setup_logger, STREAMLIT_THEME, STREAMLIT_PAGE_TITLE, STREAMLIT_LAYOUT
)

logger = setup_logger(__name__)

# ============ FILE PATHS ============
HISTORY_FILE = project_root / "data" / "conversation_history.json"

# ============ PAGE CONFIG ============
st.set_page_config(
    page_title=STREAMLIT_PAGE_TITLE,
    page_icon="🤖",
    layout=STREAMLIT_LAYOUT,
    initial_sidebar_state="expanded"
)

# ============ SESSION STATE INITIALIZATION ============

# Clear conversation from session state if needed
if "conversation" not in st.session_state:
    st.session_state.conversation = []

@st.cache_resource
def initialize_chatbot():
    """Initialize chatbot components once (cached)"""
    logger.info("Initializing KGQA components...")
    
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
    
    logger.info("✅ KGQA Chatbot initialized")
    return chatbot


def save_conversation(question: str, response: dict):
    """Save conversation to history file"""
    history_file = HISTORY_FILE
    history_file.parent.mkdir(exist_ok=True, parents=True)
    
    history_entry = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "answer": response["answer"],
        "entity": response.get("entity"),
        "intent": response.get("intent"),
        "confidence": response.get("confidence"),
        "processing_time": response.get("processing_time")
    }
    
    try:
        if history_file.exists():
            with open(history_file, "r", encoding="utf-8") as f:
                history = json.load(f)
        else:
            history = []
        
        history.append(history_entry)
        
        with open(history_file, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"Could not save conversation history: {e}")


def clear_conversation_history():
    """Clear all conversation history"""
    history_file = HISTORY_FILE
    try:
        if history_file.exists():
            history_file.unlink()
            st.success("✅ Lịch sử trò chuyện đã được xóa!")
            st.rerun()
        else:
            st.info("ℹ️ Không có lịch sử để xóa")
    except Exception as e:
        st.error(f"❌ Lỗi xóa lịch sử: {e}")


# ============ MAIN APP ============
def main():
    chatbot = initialize_chatbot()
    
    # Create tabs
    tab1, tab2 = st.tabs(["💬 Chat", "🕸️ Knowledge Graph"])
    
    with tab1:
        # ============ HEADER ============
        st.markdown("# 🤖 KGQA: Hỏi Đáp Thông Minh về Lịch Sử Việt Nam")
        st.markdown("""
        ### 📚 Hệ thống Trả Lời Câu Hỏi dựa trên Knowledge Graph
        
        💡 Hãy đặt câu hỏi về vua chúa, trận chiến, các triều đại của lịch sử Việt Nam!
        """)
        
        # ============ SIDEBAR ============
        with st.sidebar:
            st.markdown("### ⚙️ Cài Đặt")
            
            # Clear history button
            if st.button("🗑️ Xóa Lịch Sử Trò Chuyện", use_container_width=True):
                clear_conversation_history()
            
            st.markdown("---")
            
            st.markdown("### 📌 Câu Hỏi Mẫu:")
            example_questions = [
                "Nhà Lý do ai sáng lập?",
                "Trận Bạch Đằng xảy ra năm nào?",
                "Trần Hưng Đạo nổi tiếng với chiến thắng nào?",
                "Quang Trung nổi tiếng với gì?",
                "Nhà Nguyễn được thành lập năm nào?",
                "Hồ Chí Minh nổi tiếng với sự kiện gì?",
                "Quang Trung - Nguyễn Huệ là anh em à?",
                "Võ Nguyên Giáp có biệt danh gì?",
            ]
            
            # Gắn các nút bấm của câu hỏi mẫu ngay trong sidebar
            for i, example in enumerate(example_questions):
                if st.button(str(example), key=f"example_{i}", use_container_width=True):
                    st.session_state.selected_example = example
            
            stats = chatbot.get_stats()
            st.markdown("### 📊 Thống Kê:")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Knowledge Graph", f"{stats['kg_triples']} triples")
            with col2:
                st.metric("Cache", f"{stats['cache_size']} responses")
        
        # ============ MAIN CONTENT ============
        selected_example = st.session_state.get("selected_example", "")
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            question = st.text_input(
                "Hỏi tôi bất cứ điều gì về Lịch Sử Việt Nam:",
                value=selected_example,
                placeholder="Nhập câu hỏi của bạn...",
                key="input_question"
            )
        
        with col2:
            st.write("") # Dòng trống để cân chỉnh nút bấm ngang hàng với text_input
            st.write("")
            submit_button = st.button("🔍 Gửi", use_container_width=True, key="submit_btn")
        
        if "input_question" in st.session_state:
            st.session_state.selected_example = ""
        
        # ============ PROCESSING ============
        if submit_button or question:
            if not question:
                st.warning("⚠️ Vui lòng nhập câu hỏi!")
            else:
                with st.spinner("⏳ Đang xử lý câu hỏi..."):
                    response = chatbot.answer_question(question)
                
                save_conversation(question, response)
                
                # ============ RESULTS DISPLAY ============
                st.markdown("---")
                st.markdown("### 💬 Trả Lời:")
                st.info(response["answer"])
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(
                        "🎯 Độ Tin Cậy",
                        f"{response['confidence']*100:.1f}%",
                        delta="High" if response['confidence'] > 0.7 else "Low"
                    )
                
                with col2:
                    st.metric(
                        "⚡ Thời Gian",
                        f"{response['processing_time']}s",
                        help="Thời gian xử lý"
                    )
                
                with col3:
                    st.metric(
                        "📖 Thực Thể",
                        response["entity"] or "Unknown",
                        help="Thực thể chính được nhận diện"
                    )
                
                with st.expander("🔍 Chi Tiết Xử Lý (Debug)"):
                    st.subheader("1️⃣ NLP Understanding")
                    debug = response["debug_info"]
                    nlp_result = debug.get("nlp_result", {})
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Intent:** {response.get('intent')}")
                        st.write(f"**Entities:** {nlp_result.get('entities', [])}")
                    
                    with col2:
                        st.write(f"**Confidence:** {response.get('confidence'):.2f}")
                    
                    st.subheader("2️⃣ SPARQL Query")
                    sparql_query = debug.get("sparql_query")
                    if sparql_query:
                        st.code(sparql_query, language="sql")
                    
                    st.subheader("3️⃣ Knowledge Graph Results")
                    kg_results = response.get("kg_results", [])
                    if kg_results:
                        for i, result in enumerate(kg_results, 1):
                            st.write(f"{i}. {result}")

        # ============ CONVERSATION HISTORY ============
        st.markdown("---")
        with st.expander("📜 Lịch Sử Trò Chuyện"):
            history_file = Path("data/conversation_history.json")
            
            if history_file.exists():
                try:
                    with open(history_file, "r", encoding="utf-8") as f:
                        history = json.load(f)
                    
                    if history:
                        st.write(f"Tổng số câu hỏi: **{len(history)}**")
                        
                        for entry in reversed(history[-10:]):
                            timestamp = entry.get("timestamp", "Unknown")
                            hist_question = entry.get("question", "")
                            answer = entry.get("answer", "")
                            
                            st.write(f"**{timestamp}**")
                            st.write(f"❓ {hist_question}")
                            st.write(f"✅ {answer[:100]}..." if len(answer) > 100 else f"✅ {answer}")
                            st.write("---")
                    else:
                        st.info("Chưa có lịch sử trò chuyện")
                except Exception as e:
                    st.warning(f"Could not load history: {e}")
            else:
                st.info("Chưa có lịch sử trò chuyện")
        
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: gray;'>
        🚀 KGQA v1.0 | Knowledge Graph Question Answering for Vietnamese History<br/>
        Developed with ❤️ | Powered by Python, Streamlit, RDFlib, Groq LLM
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()