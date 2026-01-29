import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- 데이터베이스 설정 ---
DB_FILE = "budget.db"

def init_db():
    """데이터베이스와 테이블을 초기화하는 함수"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # expenses 테이블 생성 (만약 없으면)
    # id: 고유번호, timestamp: 기록시간, user: 사용자, item: 사용내역, amount: 금액
    c.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user TEXT NOT NULL,
            item TEXT NOT NULL,
            amount REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def add_expense(user, item, amount):
    """사용 내역을 데이터베이스에 추가하는 함수"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO expenses (timestamp, user, item, amount) VALUES (?, ?, ?, ?)",
              (timestamp, user, item, amount))
    conn.commit()
    conn.close()

def get_all_expenses():
    """모든 사용 내역을 데이터베이스에서 읽어오는 함수"""
    conn = sqlite3.connect(DB_FILE)
    # pandas를 사용해 SQL 쿼리 결과를 바로 DataFrame으로 변환
    df = pd.read_sql_query("SELECT * FROM expenses", conn)
    conn.close()
    return df

# --- 앱 시작시 데이터베이스 초기화 ---
init_db()


# --- 페이지 기본 설정 ---
st.set_page_config(page_title="부서 회의비 실시간 관리 (SQLite)", page_icon="👥")


# --- 제목 ---
st.title("👥 부서 회의비 실시간 관리")
st.warning("⚠️ 주의: 이 버전은 데모용으로, 기록된 데이터는 예고 없이 초기화될 수 있습니다.")
st.write("팀원들과 함께 사용하는 부서 회의비를 실시간으로 기록하고 확인합니다.")


# --- 1. 예산 설정 (수동 입력) ---
st.subheader("1. 총 회의비 예산")
total_budget = st.number_input("이번 달 총 예산을 입력하세요 (원):", min_value=0.0, format="%.0f", key="total_budget_input")

st.markdown("---")

# --- 데이터 읽기 및 현황 계산 ---
st.subheader("2. 실시간 현황")

# 데이터베이스에서 데이터 읽어오기
existing_data = get_all_expenses()

# 총 사용액 계산
total_expenses = existing_data["amount"].sum()
remaining_budget = total_budget - total_expenses

# 현황 표시
col1, col2, col3 = st.columns(3)
col1.metric("총 예산", f"{total_budget:,.0f} 원")
col2.metric("총 사용", f"{total_expenses:,.0f} 원")
col3.metric("남은 예산", f"{remaining_budget:,.0f} 원", delta=f"{-total_expenses:,.0f}")

if total_budget > 0:
    progress = total_expenses / total_budget
    st.progress(min(progress, 1.0))

st.markdown("---")

# --- 3. 사용 내역 입력 ---
st.subheader("3. 사용 내역 입력")
with st.form(key='expense_form', clear_on_submit=True):
    col1, col2, col3 = st.columns(3)
    user_name = col1.text_input("사용자:")
    item_input = col2.text_input("사용 내역:")
    amount_input = col3.number_input("금액 (원):", min_value=0.0, format="%.0f")
    
    submit_button = st.form_submit_button(label='사용 내역 추가')

    if submit_button:
        if not user_name or not item_input or amount_input <= 0:
            st.warning("사용자, 사용 내역, 금액을 모두 올바르게 입력해주세요.")
        else:
            add_expense(user_name, item_input, amount_input)
            st.success("사용 내역이 성공적으로 추가되었습니다!")

st.markdown("---")

# --- 4. 전체 사용 내역 목록 ---
st.subheader("4. 전체 사용 내역 목록")
# 'id' 컬럼은 보이지 않게 처리하고, 최신순으로 정렬
display_df = existing_data.drop(columns=['id']).sort_values(by="timestamp", ascending=False)
st.dataframe(display_df)
