import urllib.parse
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import os

# ================= 設定區 =================
# 你想追蹤的關鍵字清單
TARGET_KEYWORDS = ["魏嘉賢", "張峻", "游淑貞", "花蓮"]

# 從雲端環境變數讀取安全憑證
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
# ==========================================

def fetch_google_news(keyword, max_results=3):
    """抓取 Google News RSS 並組合成 HTML 格式字串"""
    encoded_keyword = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    section_text = f"<b>【{keyword}】最新動態</b>\n"
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        root = ET.fromstring(response.content)
        articles = root.findall('.//item')
        
        if not articles:
            return section_text + "展開搜尋後未發現新報導。\n\n"
            
        for i, item in enumerate(articles[:max_results]):
            title = item.find('title').text
            # 清洗特殊符號避免 HTML 解析失敗
            title = title.replace("<", "&lt;").replace(">", "&gt;")
            link = item.find('link').text
            section_text += f"{i+1}. <a href='{link}'>{title}</a>\n"
            
        return section_text + "\n"
    except Exception as e:
        return section_text + f"⚠️ 抓取此欄位發生異常: {e}\n\n"

def send_telegram(message):
    """呼叫 Telegram API 發送訊息"""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("錯誤：找不到 Telegram 配置變數！")
        return
        
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True # 關閉網頁預覽，版面更整齊
    }
    
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("推播成功！")
    else:
        print(f"推播失敗，狀態碼：{response.status_code}，錯誤訊息：{response.text}")

if __name__ == "__main__":
    today = datetime.now().strftime('%Y-%m-%d')
    report_content = f"📰 <b>地方動態情報早報 ({today})</b>\n\n"
    
    for kw in TARGET_KEYWORDS:
        report_content += fetch_google_news(kw, max_results=3)
        
    send_telegram(report_content)