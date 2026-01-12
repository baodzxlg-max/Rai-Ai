import streamlit as st
import google.generativeai as genai

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="Rai Novel - Story Architect", layout="wide", page_icon="📚")

# --- CSS TÙY CHỈNH (Giống ảnh mẫu) ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; justify-content: center; }
    .stTabs [data-baseweb="tab"] {
        background-color: #1e2130;
        border-radius: 20px;
        padding: 8px 20px;
        color: white;
    }
    .stTabs [aria-selected="true"] { background-color: #6c5ce7 !important; }
    div[data-testid="stExpander"] { background-color: #1e2130; border: none; border-radius: 10px; }
    .copy-box {
        background-color: #262730;
        border-left: 5px solid #6c5ce7;
        padding: 15px;
        border-radius: 5px;
        font-family: 'Courier New', Courier, monospace;
    }
    </style>
    """, unsafe_allow_html=True)

# --- QUẢN LÝ API KEY ---
# Lấy từ Secrets (Vercel/Streamlit) hoặc nhập tay
api_key = st.secrets.get("GOOGLE_API_KEY") or st.sidebar.text_input("Nhập API Key", type="password")

if not api_key:
    st.warning("⚠️ Vui lòng cấu hình API Key để bắt đầu sáng tác.")
    st.stop()

genai.configure(api_key=api_key)

# --- THIẾT LẬP HỆ THỐNG ---
system_prompt = """
Role: Bạn là trợ lý AI chuyên viết truyện và fanfiction cao cấp.
Yêu cầu:
1. Tiếng Việt: Chuẩn Unicode, không lỗi dấu, văn phong mượt mà.
2. Fanfiction: Dùng Google Search để tra cứu tính cách nhân vật và sự kiện gốc.
3. Liên kết: Kết nối các đoạn văn theo logic sự kiện được cung cấp.
4. Trình bày: Nội dung truyện quan trọng phải nằm trong block code để người dùng bấm nút Copy 1 chạm.
"""

# Khởi tạo Model (Gemini 1.5 Pro hỗ trợ Search tốt nhất)
model = genai.GenerativeModel(
    model_name="gemini-1.5-pro",
    system_instruction=system_prompt,
    tools=[{'google_search': {}}]
)

# Khởi tạo lịch sử chat
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_session" not in st.session_state:
    st.session_state.chat_session = model.start_chat(history=[])

# --- GIAO DIỆN PHÍA TRÊN ---
st.markdown("<h3 style='text-align: center;'>Rai Novel</h3>", unsafe_allow_html=True)

# Tabs điều hướng giống trong ảnh mẫu
tab_main, tab_fanfic, tab_timeline = st.tabs(["📝 Truyện", "🎭 Fanfic", "⏳ Dòng thời gian"])

with tab_main:
    st.markdown("<h1 style='text-align: center;'>Bắt đầu Sáng tạo</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Chào bạn, tôi có thể giúp gì cho câu chuyện của bạn hôm nay?</p>", unsafe_allow_html=True)

with tab_fanfic:
    with st.expander("Chi tiết Fanfic", expanded=True):
        fanfic_topic = st.text_input("Chủ đề Fanfic (vd: Harry Potter, Naruto)...")
        canon_event = st.text_area("Sự kiện gốc cần tập trung (tùy chọn)...")

# --- HIỂN THỊ NỘI DUNG CHAT ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- XỬ LÝ NHẬP LIỆU ---
if prompt := st.chat_input("Nhập yêu cầu của bạn ở đây..."):
    # Nếu đang ở tab Fanfic, bổ sung thông tin vào prompt
    full_prompt = prompt
    if fanfic_topic:
        full_prompt = f"Bối cảnh Fanfic {fanfic_topic}. Sự kiện gốc: {canon_event}. Yêu cầu: {prompt}"

    # Hiển thị tin nhắn người dùng
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI trả lời
    with st.chat_message("assistant"):
        with st.spinner("Đang nghiên cứu và viết bài..."):
            response = st.session_state.chat_session.send_message(full_prompt)
            ai_text = response.text
            
            st.markdown(ai_text)
            
            # Tạo khung Copy riêng biệt cho văn bản truyện
            st.code(ai_text, language="text") # Đây là nút Copy "1 chạm"
            
            st.session_state.messages.append({"role": "assistant", "content": ai_text})
