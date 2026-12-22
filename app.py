import os
import streamlit as st
from sojourners_trail import (
    SojournersTrailGame,
    SQUARE_LORE,
    VICTORY_SP,
    ASCENSION_HP,
)

st.set_page_config(
    page_title="Sojourners' Trail",
    page_icon="🧭",
    layout="wide",
)

# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================
if "game" not in st.session_state:
    st.session_state.game = SojournersTrailGame(num_players=8, verbose=False)
    st.session_state.turn_idx = 0
    st.session_state.status = "Ready! Click **Roll Turn** to begin."
    st.session_state.outcome = None  # None, "VICTORY", "DEFEAT"
    st.session_state.active_lore = None
    st.session_state.show_lore = True
    st.session_state.sim_results = None

game: SojournersTrailGame = st.session_state.game


# ============================================================
# LORE POP-UP DIALOG (Modal)
# ============================================================
@st.dialog("Historical & Literary Context", width="medium")
def show_lore_modal(lore: dict):
    st.caption(f"TAG: **{lore['tag']}**")
    st.subheader(lore["title"])
    st.write(lore["text"])
    if os.path.exists("sojourners_trail_poster.jpg"):
        st.image("sojourners_trail_poster.jpg", use_container_width=True)
    if st.button("Continue Turn", type="primary", use_container_width=True):
        st.session_state.active_lore = None
        st.rerun()


# ============================================================
# TURN EXECUTION LOGIC
# ============================================================
def execute_turn():
    if st.session_state.outcome:
        return

    p = game.players[st.session_state.turn_idx]
    game.phase_1_upkeep(p)
    roll = game.move_player(p)
    landed_pos = p.pos
    game.resolve_square(p)
    game.maybe_upgrade_square(p)
    game.check_ascension(p)

    # Check if this landing should trigger a lore pop-up
    if st.session_state.show_lore:
        key = (p.level, landed_pos)
        if key in SQUARE_LORE:
            st.session_state.active_lore = SQUARE_LORE[key]

    board = game.l1_board if p.level == 1 else game.l2_board
    sq_name = board[p.pos].name
    st.session_state.status = (
        f"**{p.name} ({p.archetype})** rolled **{roll}** → "
        f"Level {p.level} • **{sq_name}** (Sq {p.pos})"
    )

    # Advance turn
    st.session_state.turn_idx = (st.session_state.turn_idx + 1) % len(game.players)

    # End of full round
    if st.session_state.turn_idx == 0:
        game.round_num += 1
        game.end_of_round_solidarity()
        game.resolve_global_cards_end_of_round()

        for check_p in game.players:
            if check_p.level == 1 and check_p.hp <= 0:
                st.session_state.outcome = "DEFEAT"
                st.session_state.status = (
                    f"DEFEAT in Round {game.round_num}: "
                    f"{check_p.name} ({check_p.archetype}) ended at {check_p.hp:,} HP."
                )
                return

        if game.all_ascended and game.collective_sp >= VICTORY_SP:
            st.session_state.outcome = "VICTORY"
            st.session_state.status = (
                f"VICTORY in Round {game.round_num}! "
                f"Collective SP: {game.collective_sp:,}"
            )


def run_20_game_sim():
    outcomes = {"VICTORY": 0, "DEFEAT": 0, "TIMEOUT": 0}
    win_rounds = []
    rows = []

    for i in range(1, 21):
        g = SojournersTrailGame(num_players=8, verbose=False)
        res = g.run(max_rounds=500)
        outcomes[res] += 1
        if res == "VICTORY":
            win_rounds.append(g.round_num)
        rows.append(
            {
                "Game": i,
                "Outcome": res,
                "Rounds": g.round_num,
                "Collective SP": f"{g.collective_sp:,}",
            }
        )

    avg_win = f"{sum(win_rounds) / len(win_rounds):.1f}" if win_rounds else "N/A"
    st.session_state.sim_results = {
        "outcomes": outcomes,
        "avg_win": avg_win,
        "rows": rows,
    }


# ============================================================
# SIDEBAR: CONTROLS & SETTINGS
# ============================================================
with st.sidebar:
    st.title("Sojourners' Trail")
    st.caption("Two-Tier Cooperative Engine (HP → SP)")
    st.divider()

    st.session_state.show_lore = st.toggle(
        "Show Historical / Literary Lore Pop-ups",
        value=st.session_state.show_lore,
    )

    if st.button("Roll Turn", type="primary", use_container_width=True, disabled=bool(st.session_state.outcome)):
        execute_turn()
        st.rerun()

    if st.button("Run 20-Game Simulation", use_container_width=True):
        run_20_game_sim()

    if st.button("Reset Game", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

    if os.path.exists("sojourners_trail_poster.jpg"):
        st.divider()
        st.image("sojourners_trail_poster.jpg", use_container_width=True)


# ============================================================
# MAIN DASHBOARD
# ============================================================
st.markdown(f"### {st.session_state.status}")

# Top Metrics Row
m1, m2, m3, m4 = st.columns(4)
m1.metric("Round", game.round_num)
m2.metric("Ascended Players", f"{sum(1 for p in game.players if p.level == 2)} / 8")
m3.metric("Collective SP", f"{game.collective_sp:,}")
m4.metric("SP Progress", f"{min(100, int((game.collective_sp / VICTORY_SP) * 100))}%")
st.progress(min(1.0, game.collective_sp / VICTORY_SP))

# Trigger Lore Modal if active
if st.session_state.active_lore:
    show_lore_modal(st.session_state.active_lore)

# End Screens with Posters
if st.session_state.outcome == "VICTORY":
    st.success("COLLECTIVE RESONANCE ACHIEVED — VICTORY!")
    if os.path.exists("architect_victory.jpg"):
        st.image("architect_victory.jpg", width=480)
elif st.session_state.outcome == "DEFEAT":
    st.error("THE GRIOT'S LAMENT — COLLECTIVE DEFEAT")
    if os.path.exists("griot_lament.jpg"):
        st.image("griot_lament.jpg", width=480)

# Tabs for Clean Layout
tab_players, tab_boards, tab_sim = st.tabs(
    ["8 Archetypes", "Physical & Spiritual Boards", "20-Game Simulator"]
)

with tab_players:
    cols = st.columns(4)
    for i, p in enumerate(game.players):
        with cols[i % 4]:
            is_active = i == st.session_state.turn_idx and not st.session_state.outcome
            border = True
            with st.container(border=border):
                marker = "▶ " if is_active else ""
                st.markdown(f"**{marker}{p.name}: {p.archetype}**")
                board = game.l1_board if p.level == 1 else game.l2_board
                st.caption(f"Level {p.level} • Sq {p.pos}: {board[p.pos].name}")
                st.write(f"**HP:** {p.hp:,} / {ASCENSION_HP:,}")
                st.write(f"**SP:** {p.sp:,}")
                if p.active_cards:
                    st.caption("Active: " + ", ".join(c.name for c in p.active_cards))

with tab_boards:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Level 1: Physical Plane")
        l1_data = []
        for num, sq in game.l1_board.items():
            occupants = ", ".join(
                p.archetype.replace("The ", "")
                for p in game.players
                if p.level == 1 and p.pos == num
            )
            l1_data.append(
                {
                    "Sq": num,
                    "Location": sq.name,
                    "Type": sq.sq_type,
                    "Value": f"{sq.current_value:+,}",
                    "Upgrade": f"+{sq.upgrade_bonus:,}" if sq.upgrade_bonus else "—",
                    "Players": occupants,
                }
            )
        st.dataframe(l1_data, hide_index=True, use_container_width=True)

    with c2:
        st.subheader("Level 2: Spiritual Plane")
        l2_data = []
        for num, sq in game.l2_board.items():
            occupants = ", ".join(
                p.archetype.replace("The ", "")
                for p in game.players
                if p.level == 2 and p.pos == num
            )
            l2_data.append(
                {
                    "Sq": num,
                    "Location": sq.name,
                    "Type": sq.sq_type,
                    "Value": f"{sq.current_value:+,}",
                    "Players": occupants,
                }
            )
        st.dataframe(l2_data, hide_index=True, use_container_width=True)

with tab_sim:
    if st.session_state.sim_results:
        res = st.session_state.sim_results
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Victories", res["outcomes"]["VICTORY"])
        s2.metric("Defeats", res["outcomes"]["DEFEAT"])
        s3.metric("Timeouts", res["outcomes"]["TIMEOUT"])
        s4.metric("Avg Win Round", res["avg_win"])
        st.dataframe(res["rows"], hide_index=True, use_container_width=True)
    else:
        st.info("Click **Run 20-Game Simulation** in the sidebar to test balance across 20 runs.")