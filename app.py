import streamlit as st
from analyzer import ChatAnalyzer, LineChatParser
import io

# Page config
st.set_page_config(
    page_title="甲氣探測器 (GayChat Analyzer)",
    page_icon="🏳️‍🌈",
    layout="centered"
)

# Custom CSS for aesthetics
st.markdown("""
    <style>
    .main {
        background-color: #f0f2f6;
    }
    .stTextArea textarea {
        background-color: #ffffff;
        color: #333333;
    }
    .stButton>button {
        color: white;
        background: linear-gradient(45deg, #FF0000, #FF7F00, #FFFF00, #00FF00, #0000FF, #4B0082, #9400D3);
        border: none;
        font-weight: bold;
    }
    .result-card {
        padding: 20px;
        border-radius: 10px;
        background-color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        margin-top: 20px;
    }
    .score-text {
        font-size: 3em;
        font-weight: bold;
        background: -webkit-linear-gradient(45deg, #FF0000, #FF7F00, #FFFF00, #00FF00, #0000FF, #4B0082, #9400D3);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    </style>
    """, unsafe_allow_html=True)

# Title and Header
st.title("🏳️‍🌈 甲氣探測器")
st.markdown("### 貼上聊天記錄，看看對方的甲氣指數有多高！")
st.caption("Disclaimer: This tool is for entertainment purposes only. 僅供娛樂，請勿走心。")

# Tabs for input method
tab1, tab2 = st.tabs(["💬 貼上文字 (Paste Text)", "📂 上傳檔案 (Upload LINE File)"])

with tab1:
    chat_text = st.text_area("在此貼上對話內容...", height=200, placeholder="例如：真的發芬，那個麵店老闆超天菜...")
    
    # Checkbox for Male
    is_male = st.checkbox("對方是生理男嗎？ (Is target male?)", key="male_check_1")
    
    if st.button("開始分析 (Analyze Text)"):
        if chat_text.strip():
            analyzer = ChatAnalyzer()
            # Pass user_name as empty or generic
            result = analyzer.analyze(chat_text, is_male=is_male)
            
            # Display Results (Same as before)
            st.markdown(f"""
            <div class="result-card">
                <h2>甲氣指數 (Gayness Score)</h2>
                <div class="score-text">{result['score']}%</div>
                <p>{analyzer.get_comment(result['score'])}</p>
                <div style="margin-top: 20px; border: 3px dashed #ff4b4b; background-color: #ffe6e6; padding: 20px; border-radius: 15px;">
                    <p style="margin-bottom: 15px; font-size: 1.8em; font-weight: bold; color: #d32f2f; text-align: center;">��🔥 惡魔般的誘惑 (Devil's Choice) 🔥😈</p>
                    <div style="display: flex; justify-content: center; gap: 15px; flex-wrap: wrap;">
                        <a href="https://s.shopee.tw/1BFL1RrAXv" target="_blank" style="text-decoration: none; font-size: 1.3em; background: white; padding: 10px 15px; border-radius: 10px; border: 2px solid #ff4b4b; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">� 必須敗家 1 😈</a>
                        <a href="https://s.shopee.tw/5fhkNqJsky" target="_blank" style="text-decoration: none; font-size: 1.3em; background: white; padding: 10px 15px; border-radius: 10px; border: 2px solid #ff4b4b; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">� 剁手推薦 2 😈</a>
                        <a href="https://s.shopee.tw/30gzD1ECFZ" target="_blank" style="text-decoration: none; font-size: 1.3em; background: white; padding: 10px 15px; border-radius: 10px; border: 2px solid #ff4b4b; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">� 靈魂伴侶 3 😈</a>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.subheader("🔍 偵測到的關鍵字 (Detected Keywords)")
            if result['details']:
                st.write(" / ".join(result['details']))
            else:
                st.write("沒有偵測到明顯的甲甲用語。(No specific slang detected.)")
            
            if result['score'] > 50:
                st.balloons()
        else:
            st.warning("請先輸入文字喔！(Please enter some text!)")

with tab2:
    uploaded_file = st.file_uploader("上傳 LINE 聊天記錄 (.txt)", type="txt")
    if uploaded_file is not None:
        # Read file
        stringio = io.StringIO(uploaded_file.getvalue().decode("utf-8"))
        file_content = stringio.read()
        
        # Parse
        parser = LineChatParser()
        df = parser.parse(file_content)
        
        if not df.empty:
            st.success(f"成功讀取 {len(df)} 則訊息！")
            
            # User selection
            users = df['Name'].unique().tolist()
            selected_user = st.selectbox("請選擇要分析的對象 (Select Person)", users)
            
            # Checkbox for Male (Tab 2)
            # Try to guess if "趙🦴盛" is selected -> Auto check?
            default_male = False
            if "趙🦴盛" in selected_user:
                default_male = True
                
            is_male_file = st.checkbox("對方是生理男嗎？ (Is target male?)", value=default_male, key="male_check_2")

            if st.button("分析此人 (Analyze This Person)"):
                # Filter messages
                user_msgs = df[df['Name'] == selected_user]['Message'].tolist()
                full_text = " ".join(user_msgs)
                
                # Analyze
                analyzer = ChatAnalyzer()
                result = analyzer.analyze(full_text, is_male=is_male_file, user_name=selected_user)
                
                # Display Results
                st.markdown(f"""
                <div class="result-card">
                    <h2>{selected_user} 的甲氣指數</h2>
                    <div class="score-text">{result['score']}%</div>
                    <p>{analyzer.get_comment(result['score'])}</p>
                    <div style="margin-top: 20px; border: 3px dashed #ff4b4b; background-color: #ffe6e6; padding: 20px; border-radius: 15px;">
                        <p style="margin-bottom: 15px; font-size: 1.8em; font-weight: bold; color: #d32f2f; text-align: center;">😈🔥 惡魔般的誘惑 (Devil's Choice) 🔥😈</p>
                        <div style="display: flex; justify-content: center; gap: 15px; flex-wrap: wrap;">
                            <a href="https://s.shopee.tw/1BFL1RrAXv" target="_blank" style="text-decoration: none; font-size: 1.3em; background: white; padding: 10px 15px; border-radius: 10px; border: 2px solid #ff4b4b; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">� 必須敗家 1 😈</a>
                            <a href="https://s.shopee.tw/5fhkNqJsky" target="_blank" style="text-decoration: none; font-size: 1.3em; background: white; padding: 10px 15px; border-radius: 10px; border: 2px solid #ff4b4b; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">� 剁手推薦 2 😈</a>
                            <a href="https://s.shopee.tw/30gzD1ECFZ" target="_blank" style="text-decoration: none; font-size: 1.3em; background: white; padding: 10px 15px; border-radius: 10px; border: 2px solid #ff4b4b; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);">� 靈魂伴侶 3 😈</a>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.subheader("🔍 偵測到的關鍵字")
                if result['details']:
                    st.write(" / ".join(result['details']))
                else:
                    st.write("沒有偵測到明顯的甲甲用語。")

                if result['score'] > 50:
                    st.balloons()
        else:
            st.error("無法解析檔案，請確認是 LINE 的文字匯出檔 (.txt)。")

# Footer
st.markdown("---")
st.markdown("Dedicated to finding your sisters. 👯‍♀️ | [支持我們 (Shopee Affiliate)](https://s.shopee.tw/8AP5LC1BSr)")
