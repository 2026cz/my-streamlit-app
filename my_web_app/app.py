import os
import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from pathlib import Path

# 1. 從 Streamlit Secrets 讀取 JSON 內容
# 假設您在 Secrets 裡設定的 key 是 "gcp_service_account"
creds_dict = st.secrets["gcp_service_account"]

# 2. 設定權限範圍
scope = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']

# 3. 使用字典進行認證 (不再需要讀取檔案)
creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
client = gspread.authorize(creds)

# 4. 打開試算表 (請將下方的 ID 換成你自己的)
# 獲取方式：打開你的試算表，網址列中 /d/ 後面到 /edit 前面那串亂碼就是 ID
spreadsheet_id = "1cgP0Uiu2AL3pmOjsRW5p2f0t-blCo2TjpYwWEKO82z0"

try:
    sheet = client.open_by_key(spreadsheet_id).sheet1

    # 測試：讀取第一格資料
    data = sheet.get_all_records()
    st.write("成功連線到試算表！")
    st.write(data)

except Exception as e:
    st.error(f"發生錯誤：{e}")
    st.write("請確認：")
    st.write("1. 試算表 ID 是否正確。")
    st.write("2. 是否已將 credentials.json 內的 client_email 加入試算表的「共用」名單中。")

BASE_DIR = Path(__file__).parent
MENU_IMAGE = BASE_DIR / "123.jpg"

@st.dialog("飲料菜單", width="large")
def show_menu():
    st.image(MENU_IMAGE, use_container_width=True)

st.subheader("📋 飲料菜單")
st.image(MENU_IMAGE, width=400)

if st.button("🔍 放大檢視菜單"):
    show_menu()


st.title("飲料統計測試")

# 建立一個表單
with st.form("input_form", clear_on_submit=True):
    st.write("請填寫以下資訊：")

    # 建立輸入欄位
    user_name = st.text_input("姓名")
    user_items = st.text_input("品項")

    user_Sweetness = st.selectbox(
        "甜度",
        ["正常甜(10分糖)", "少糖(7分糖)", "半糖(5分糖)", "微糖(3分糖)", "無糖"]
    )

    user_icecubes = st.selectbox(
        "冰塊",
        ["正常冰", "少冰", "微冰", "去冰", "熱"]
    )

    user_topping = st.selectbox(
        "加料",
        ["無", "波波", "椰果", "雙Q果", "波霸", "紅萱粉粿(限冷飲)","綠茶凍","開心果脆脆","芝芝","金絨芝芝","開心果芝芝"]
    )

    user_note = st.text_input("備註")

    # 送出按鈕
    submitted = st.form_submit_button("送出資料")

    if submitted:
        if user_name == "":
            st.warning("姓名不能空白喔！")
        else:
            new_row = [user_name, user_items, user_Sweetness, user_icecubes]

            # 在第一欄（姓名欄）尋找相同的姓名
            try:
                cell = sheet.find(user_name, in_column=1)
            except Exception:
                cell = None  # 找不到時 gspread 會拋出例外

            if cell:
                # 找到相同姓名：更新該列（cell.row 為列號）
                sheet.update(f"A{cell.row}:D{cell.row}", [new_row])
                st.success(f"{user_name} 的資料已覆蓋更新！")
            else:
                # 找不到：新增一列
                sheet.append_row(new_row)
                st.success(f"感謝 {user_name}，資料已成功存入！")

# 顯示目前的資料庫內容
st.divider()
st.subheader("目前的資料庫內容")
data = sheet.get_all_records()
df = pd.DataFrame(data)
st.dataframe(df)

# 這裡加一個檢查，避免資料為空時報錯
if not df.empty:
    # 新增一個計數欄位
    df['杯數'] = 1

    # 統計分組
    # 注意：這裡的欄位名稱必須與你 Google Sheet 的第一列標題完全對應
    summary_df = df.groupby(['品項', '甜度', '冰塊'], as_index=False)['杯數'].sum()

    st.subheader("📊 飲料統計結果")
    st.dataframe(summary_df, use_container_width=True)

    st.divider()
    st.subheader("📝 原始資料清單")
    st.dataframe(df.drop(columns=['杯數']), use_container_width=True)
else:
    st.write("目前尚無資料。")
