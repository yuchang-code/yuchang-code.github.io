
import streamlit as st
from google import genai
from google.genai import types
import os

# 網頁基本設定
st.set_page_config(
    page_title="電波語錄產生器",
    page_icon="📡",
    layout="centered"
)

# 自訂 CSS：把「圖一」固定在畫面左下角，並調整整體簡約電波感
st.markdown("""
    <style>
    /* 預留左下角固定圖片容器 (圖一) */
    .bottom-left-img {
        position: fixed;
        bottom: 20px;
        left: 20px;
        width: 140px;
        z-index: 999;
        opacity: 0.9;
        pointer-events: none;
    }
    /* 電波語錄輸出卡片樣式 */
    .quote-box {
        background-color: #f4f6f9;
        border-left: 5px solid #6c5ce7;
        padding: 25px;
        border-radius: 10px;
        font-size: 1.3rem;
        line-height: 1.8;
        color: #2d3436;
        margin-top: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    </style>
""", unsafe_allow_html=True)

# 讀取左下角圖片 (圖一) - 如果檔案存在就顯示
if os.path.exists("img1.png"):
    import base64
    with open("img1.png", "rb") as f:
        img1_b64 = base64.b64encode(f.read()).decode()
    st.markdown(
        f'<img src="data:image/png;base64,{img1_b64}" class="bottom-left-img">',
        unsafe_allow_html=True
    )

# --- 標題區域 (預留圖三圖標) ---
col_icon, col_title = st.columns([1, 7])
with col_icon:
    if os.path.exists("img3.png"):
        st.image("img3.png", width=65)
    else:
        st.markdown("<h1 style='margin:0;'>📡</h1>", unsafe_allow_html=True)

with col_title:
    st.title("電波語錄")

st.caption("輸入一個關鍵字，接收來自宇宙不負責任的奇妙電波。")

# --- 側邊欄：API Key 設定 ---
with st.sidebar:
    st.header("⚙️ 設定")
    # 優先讀取 Streamlit Secrets，沒有的話才讓使用者手動輸入
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("已自動載入系統 API Key")
    else:
        api_key = st.text_input("輸入 Google Gemini API Key", type="password")
        st.info("佈署到 Streamlit Cloud 時，建議將 Key 設定在 Secrets 中。")

# --- 核心生成函式 ---
def generate_denpa_quote(keyword: str, key: str) -> str:
    client = genai.Client(api_key=key)
    
    system_instruction = """
    你是一個電波系語錄產生器。你的任務是根據使用者輸入的關鍵字，創造出一句「包含該關鍵字」的全新語錄。
    
    【風格要求】
    1. 輕鬆、詼諧、跳躍性思考、帶點無厘頭的邏輯謬誤，讓人看完會愣一下然後覺得「好像有點道理又完全沒道理」。
    2. 絕對不要套用公式化模板，每次都要用完全不同的切入點、比喻或荒謬的科學/哲學推論。
    3. 長度控制在 15～45 字之間，簡短有力。
    4. 絕對禁止任何腥羶色（暴力、色情、低俗）與政治相關內容。
    5. 直接輸出語錄本身即可，不要加任何解釋、前言或引號。

    【風格範例】
    關鍵字：魚類
    輸出：會游泳的人其實就是沒有魚鰭的魚，四捨五入我們都是魚。
    """
    
    prompt = f"請用這個關鍵字生成一句全新的電波系語錄：{keyword}"
    
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=1.3,  # 拉高隨機性，確保每次結果都不一樣且充滿創意
        )
    )
    return response.text.strip()

# --- 主互動區 (對應圖二排版) ---
keyword = st.text_input("輸入你的關鍵字", placeholder="例如：魚類、咖啡、禮拜一、電風扇...")

if st.button("✨ 接收電波", use_container_width=True, type="primary"):
    if not api_key:
        st.warning("請先在左側設定欄輸入 Google Gemini API Key！")
    elif not keyword.strip():
        st.warning("請輸入一個關鍵字才能對焦電波喔！")
    else:
        with st.spinner("正在調整天線頻率..."):
            try:
                result = generate_denpa_quote(keyword.strip(), api_key)
                st.markdown(f'<div class="quote-box">{result}</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"電波接收失敗，請檢查 API Key 或稍後再試：{e}")
