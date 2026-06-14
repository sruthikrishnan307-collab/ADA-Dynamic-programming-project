import streamlit as st
import random

# --- DYNAMIC PROGRAMMING LOGIC ---
def solve_coin_row(coins):
    n = len(coins)
    if n == 0:
        return 0, []
    if n == 1:
        return coins[0], [0]

    dp = [0] * (n + 1)
    dp[1] = coins[0]

    for i in range(2, n + 1):
        dp[i] = max(dp[i-1], dp[i-2] + coins[i-1])

    chosen_indices = []
    i = n
    while i > 0:
        if dp[i] == dp[i-1]:
            i -= 1
        else:
            chosen_indices.append(i - 1)
            i -= 2
            
    chosen_indices.reverse()
    return dp[n], chosen_indices

# --- STEAMLIT INTERFACE CONFIG ---
st.set_page_config(page_title="DP Coin Row Game", page_icon="🪙", layout="centered")

st.title("🪙 The Coin Row Game")
st.markdown("""
Welcome! This interactive web app demonstrates the power of **Dynamic Programming**.
* **The Goal:** Maximize your total score by picking coins.
* **The Catch:** You **cannot** pick two adjacent coins!
""")

st.divider()

# --- INITIALIZE SESSION STATE ---
if 'coins' not in st.session_state:
    st.session_state.coins = [random.randint(5, 25) for _ in range(8)]
    st.session_state.player_choices = []
    st.session_state.game_over = False

# Reset Game Function
def reset_game():
    st.session_state.coins = [random.randint(5, 25) for _ in range(8)]
    st.session_state.player_choices = []
    st.session_state.game_over = False

# --- GAME PLAY BOARD ---
coins = st.session_state.coins
player_choices = st.session_state.player_choices

st.subheader("The Coin Row")
st.write("Click on a coin to collect it. Illegal adjacent choices will automatically lock.")

# Check if any moves remain BEFORE rendering
any_moves_left = False
for idx in range(len(coins)):
    if idx not in player_choices:
        if (idx - 1 not in player_choices) and (idx + 1 not in player_choices):
            any_moves_left = True

if not any_moves_left:
    st.session_state.game_over = True

# Render coins as a grid of horizontal columns
cols = st.columns(len(coins))

for idx, coin_val in enumerate(coins):
    with cols[idx]:
        is_chosen = idx in player_choices
        is_adjacent = (idx - 1 in player_choices) or (idx + 1 in player_choices)
        disabled = st.session_state.game_over or is_chosen or is_adjacent
        
        if is_chosen:
            button_label = f"Collected\n🪙 {coin_val}"
        elif is_adjacent:
            button_label = f"Locked\n❌ {coin_val}"
        else:
            button_label = f"Pick\n💰 {coin_val}"
            
        if st.button(button_label, key=f"coin_{idx}", disabled=disabled, use_container_width=True):
            st.session_state.player_choices.append(idx)
            st.rerun()

# Calculate Player Score
player_score = sum(coins[i] for i in player_choices)

# --- LIVE SCORES ---
st.metric(label="Your Current Score", value=player_score)

# --- RESULTS SECTION ---
if st.session_state.game_over:
    st.divider()
    st.subheader("🏁 Game Over! Let's See How You Did Against DP...")
    
    # Executing the fixed function call properly
    dp_score, dp_indices = solve_coin_row(coins)
    
    res_col1, res_col2 = st.columns(2)
    with res_col1:
        st.metric("Your Final Score", value=player_score)
        st.write(f"Your Picks (Indices): `{sorted(player_choices)}`")
    with res_col2:
        st.metric("DP Bot Best Score", value=dp_score)
        # Convert indices to 1-based or match visual labels
        st.write(f"DP Bot Picks (Indices): `{dp_indices}`")
        
    if player_score == dp_score:
        st.success("🏆 Perfect! You matched the mathematically optimal strategy!")
    else:
        st.warning(f"🤖 The DP Bot beat you by {dp_score - player_score} points. Dynamic Programming looks at all possible future branching choices simultaneously to guarantee the maximum output!")

# --- ACTION CONTROLS ---
st.button("🔄 Generate New Board", on_click=reset_game, type="primary")