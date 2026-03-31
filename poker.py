import streamlit as st
import random
from collections import Counter

# 🌟 修正ポイント: set_page_config は必ずimportの直後（他の処理より前）に書く！
st.set_page_config(page_title="Python Casino Poker", page_icon="🃏", layout="centered")

# --- 定数設定 ---
SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_VALUES = {r: i for i, r in enumerate(RANKS, 2)}

# --- セッション状態の初期化 ---
def init_game():
    st.session_state.deck = [(s, r) for s in SUITS for r in RANKS]
    random.shuffle(st.session_state.deck)
    st.session_state.player_hand = [st.session_state.deck.pop() for _ in range(5)]
    st.session_state.cpu_hand = [st.session_state.deck.pop() for _ in range(5)]
    st.session_state.selected_cards = [False] * 5
    st.session_state.game_state = "PLAYER_TURN"
    st.session_state.result_msg = ""

if "game_state" not in st.session_state:
    init_game()

# --- 役の判定 ---
def evaluate_hand(hand):
    ranks = sorted([RANK_VALUES[c[1]] for c in hand])
    suits = [c[0] for c in hand]
    count = Counter(ranks)
    counts = sorted(count.values(), reverse=True)
    is_flush = len(set(suits)) == 1
    
    # 🌟 修正ポイント: A-2-3-4-5 のストレート例外対応
    is_straight = False
    if len(set(ranks)) == 5 and (max(ranks) - min(ranks) == 4):
        is_straight = True
    elif ranks == [2, 3, 4, 5, 14]:
        is_straight = True

    if is_flush and is_straight and ranks == [10, 11, 12, 13, 14]: return 10, "Royal Flush 👑"
    if is_flush and is_straight: return 9, "Straight Flush"
    if counts == [4, 1]: return 8, "Four of a Kind"
    if counts == [3, 2]: return 7, "Full House"
    if is_flush: return 6, "Flush"
    if is_straight: return 5, "Straight"
    if counts == [3, 1, 1]: return 4, "Three of a Kind"
    if counts == [2, 2, 1]: return 3, "Two Pair"
    if counts == [2, 1, 1, 1]: return 2, "One Pair"
    return 1, "High Card"

# --- CPUの簡易AI ---
def cpu_ai_exchange():
    ranks = [c[1] for c in st.session_state.cpu_hand]
    count = Counter(ranks)
    for i in range(5):
        if count[st.session_state.cpu_hand[i][1]] == 1:
            st.session_state.cpu_hand[i] = st.session_state.deck.pop()

# --- カード交換と勝敗判定 ---
def draw_cards():
    # プレイヤーのカード交換
    for i, selected in enumerate(st.session_state.selected_cards):
        if selected:
            st.session_state.player_hand[i] = st.session_state.deck.pop()
    
    # CPUのカード交換
    cpu_ai_exchange()

    p_score, p_name = evaluate_hand(st.session_state.player_hand)
    c_score, c_name = evaluate_hand(st.session_state.cpu_hand)

    result_text = f"**YOU:** {p_name} 🆚 **CPU:** {c_name}\n\n"
    if p_score > c_score:
        result_text += "### ✨ YOU WIN! ✨"
    elif p_score < c_score:
        result_text += "### 💸 YOU LOSE..."
    else:
        result_text += "### 🤝 DRAW"
    
    st.session_state.result_msg = result_text
    st.session_state.game_state = "RESULT"

# ==========================================
# UI 構築エリア
# ==========================================
st.title("🃏 Python Casino Poker")
st.markdown("---")

# CPU エリア
st.subheader("🤖 CPU HAND")
cols_cpu = st.columns(5)
for i in range(5):
    with cols_cpu[i]:
        if st.session_state.game_state == "RESULT":
            s, r = st.session_state.cpu_hand[i]
            color = "#d32f2f" if s in ["♥", "♦"] else "#212121"
            st.markdown(f"<div style='text-align:center; padding:15px; border:2px solid {color}; border-radius:8px; color:{color}; font-size:28px; background-color:white; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);'>{s}<br>{r}</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='text-align:center; padding:15px; border:2px solid #01579b; border-radius:8px; background-color:#01579b; color:white; font-size:28px; box-shadow: 2px 2px 5px rgba(0,0,0,0.2);'>?<br>?</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Player エリア
st.subheader("🧑‍💻 YOUR HAND")
cols_player = st.columns(5)
for i in range(5):
    with cols_player[i]:
        s, r = st.session_state.player_hand[i]
        color = "#d32f2f" if s in ["♥", "♦"] else "#212121"
        st.markdown(f"<div style='text-align:center; padding:15px; border:2px solid {color}; border-radius:8px; color:{color}; font-size:28px; background-color:white; box-shadow: 2px 2px 5px rgba(0,0,0,0.1);'>{s}<br>{r}</div>", unsafe_allow_html=True)
        
        if st.session_state.game_state == "PLAYER_TURN":
            st.session_state.selected_cards[i] = st.checkbox("Change", key=f"card_{i}")

st.markdown("---")

# アクションエリア
if st.session_state.game_state == "PLAYER_TURN":
    st.info("💡 交換したいカードの下の「Change」にチェックを入れて、DRAWボタンを押してください。")
    if st.button("🃏 DRAW (カードを交換して勝負)", type="primary", use_container_width=True):
        draw_cards()
        st.rerun()
else:
    st.success(st.session_state.result_msg)
    if st.button("🔄 RETRY (もう一度遊ぶ)", type="primary", use_container_width=True):
        init_game()
        st.rerun()