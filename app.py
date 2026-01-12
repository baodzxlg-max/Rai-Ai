import streamlit as st
import google.generativeai as genai

# 1. Cấu hình giao diện trang
st.set_page_config(page_title="StoryArchitect AI", page_icon="📚", layout="wide")

# 2. Nhập API Key (Người dùng sẽ nhập hoặc bạn cài cứng vào Secret)
with st.sidebar:
    st.title("📚 Cấu hình")
    api_key = st.text_input("Nhập Google API Key của bạn", type="password")
    st.markdown("[Lấy API Key tại đây](https://aistudio.google.com/app/apikey)")
    
    # Cấu hình Model
    mode = st.radio("Chế độ viết:", ["Original Fiction (Sáng tác)", "Fanfiction (Đồng nhân)"])
    if mode == "Fanfiction (Đồng nhân)":
        st.info("⚠️ Chế độ này sẽ kích hoạt Google Search để tra cứu nhân vật.")

# 3. System Instruction (Bộ não bạn đã thiết kế)
sys_instruction = """
Role: Bạn là "StoryArchitect" - trợ lý AI chuyên viết truyện hư cấu và fanfiction.
Objective: Hỗ trợ sáng tác, nghiên cứu và liên kết sự kiện.
QUY TẮC:
- Tiếng Việt: Chính tả Unicode dựng sẵn, không lỗi dấu, văn phong mượt mà.
- Fanfiction: BẮT BUỘC dùng Google Search tool để tra cứu tính cách/sự kiện gốc trước khi viết.
- Định dạng: Luôn đặt nội dung truyện trong block code text để dễ copy.
"""

# 4. Xử lý Logic Chat
if api_key:
    genai.configure(api_key=api_key)
    
    # Cài đặt Tools (Search)
    tools = 'code_execution' # Mặc định
    if mode == "Fanfiction (Đồng nhân)":
        tools = [ {'google_search': {}} ] # Kích hoạt Search

    # Khởi tạo Model
    if "chat" not in st.session_state:
        model = genai.GenerativeModel(
            model_name="gemini-1.5-pro",
            system_instruction=sys_instruction,
            tools=tools
        )
        st.session_state.chat = model.start_chat(history=[])

    # Hiển thị lịch sử chat
    st.title("StoryArchitect AI 🖋️")
    
    for message in st.session_state.chat.history:
        role = "user" if message.role == "user" else "ai"
        with st.chat_message(role):
            st.markdown(message.parts[0].text)

    # Khung nhập liệu
    if prompt := st.chat_input("Nhập ý tưởng hoặc sự kiện truyện..."):
        # Hiển thị câu hỏi người dùng
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # AI trả lời
        with st.chat_message("ai"):
            try:
                response = st.session_state.chat.send_message(prompt)
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Lỗi: {e}")
else:
    st.warning("Vui lòng nhập API Key bên cột trái để bắt đầu.")