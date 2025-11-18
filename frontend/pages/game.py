import streamlit as st
import requests
import time
import uuid
import os

# Game backend (CyberAgents)
API_URL = os.environ.get("GAME_BACKEND_URL", "http://127.0.0.1:5000")

GAME_SESSION_START_PATH = "/game/session/start" #appended to API_URL to form full path
GAME_SESSION_NEXT_PATH = "/game/session/{session_id}/next"  # orchestrator advances turn
GAME_SESSION_USER_TURN_PATH = "/game/session/{session_id}/user-turn"  # user submits turn

st.set_page_config(
    page_title="CyberBOT - Game",
    page_icon="🎮",
)

# streamlit paradigm: keys are ways of storing and managing state across user interactions and reruns
SESSION_ID_KEY = "game_session_id"  # used to store curr game session id in streamlit session state
HISTORY_KEY = "game_history"    # stores list of messages/turns (games history) for curr session
AWAITING_USER_KEY = "awaiting_game_user_input" # indicates whether the game is curr waiting for user to provide input
LAST_USER_KEY = "last_game_user_id" # stores user id of last player who interacted with the game session. NOT turn/speaker
AUTO_ADVANCE_FLAG = "_auto_advanced" # session flag to control auto-advance behavior per rerun


def ensure_auth():
    # Guard the page so only authenticated users can interact with the game.
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("⚠️ Please log in to access CyberBOT.")
        st.stop()
    if "user_id" not in st.session_state or not st.session_state["user_id"]:
        st.warning("⚠️ Missing user session. Please log out and log in again.")
        st.stop()
    return st.session_state["user_id"]


def init_game_state():
    # Initialize session keys once per tab load; expand here for extra state (scores, timers, etc.).
    st.session_state.setdefault(HISTORY_KEY, [])
    st.session_state.setdefault(SESSION_ID_KEY, None)
    st.session_state.setdefault(AWAITING_USER_KEY, False)
    st.session_state.setdefault(AUTO_ADVANCE_FLAG, False)


def start_or_resume_session(user_id: str):
    # session already active for server, do nothing
    if st.session_state.get(LAST_USER_KEY) == user_id and st.session_state.get(SESSION_ID_KEY):
        return

    # else send POST req to backend API to start a new game session for the user
    session_id = str(uuid.uuid4())
    payload = {"session_id": session_id, "user_id": user_id}
    try:
        # Extend payload with difficulty level or scenario settings before calling the orchestrator.
        # NOTE this is the path to backend
        response = requests.post(f"{API_URL}{GAME_SESSION_START_PATH}", json=payload, timeout=120)
    except Exception as exc:
        st.error(f"⚠️ Unable to start the game session: {exc}")
        st.stop()

    if response.status_code != 200:
        st.error(f"⚠️ Game session could not be created: {response.text}")
        st.stop()

    # if successful update sesion with new keys
    data = response.json()
    st.session_state[SESSION_ID_KEY] = data.get("session_id")
    print("Session ID:", st.session_state[SESSION_ID_KEY])

    st.session_state[HISTORY_KEY] = []  # empty history list
    # Append both 'history' and 'messages' if present, to ensure first agent message is shown
    initial_history = data.get("history", [])
    initial_messages = data.get("messages", [])
    append_messages(initial_history)
    append_messages(initial_messages)
    st.session_state[AWAITING_USER_KEY] = data.get("awaiting_user_input", False)
    st.session_state[LAST_USER_KEY] = user_id
    st.session_state[AUTO_ADVANCE_FLAG] = False  # Reset auto-advance for new session


def append_messages(messages):
    # Normalize agent/user messages so the UI renderer stays lean; attach metadata here if needed.
    for message in messages:
        st.session_state[HISTORY_KEY].append(
            {
                "speaker": message.get("speaker", "Agent"),
                "content": message.get("body", message.get("message", "")),
            }
        )


def advance_turn():
    session_id = st.session_state.get(SESSION_ID_KEY)
    # Reset auto-advance flag so it can trigger again on next rerun
    st.session_state[AUTO_ADVANCE_FLAG] = False
    
    if not session_id:
        st.error("⚠️ Game session is not initialized.")
        return

    try:
        # Backend now returns one agent message per request (max_steps=1)
        next_path = GAME_SESSION_NEXT_PATH.format(session_id=session_id)
        response = requests.post(
            f"{API_URL}{next_path}",
            json={"user_id": st.session_state["user_id"]},
            timeout=60,
        )
    except Exception as exc:
        st.error(f"⚠️ Failed to advance the turn: {exc}")
        return

    if response.status_code != 200:
        st.error(f"⚠️ Orchestrator returned an error: {response.text}")
        return

    data = response.json()
    # With max_steps=1, we expect one message per response
    append_messages(data.get("messages", []))
    st.session_state[AWAITING_USER_KEY] = data.get("awaiting_user_input", False)
    st.rerun()


def submit_user_turn(user_text: str):
    # Handles the user's turn when the orchestrator selects them; enrich payload here with choices.
    if not user_text.strip():
        st.error("⚠️ Please enter a response before submitting.")
        return

    session_id = st.session_state.get(SESSION_ID_KEY)
    if not session_id:
        st.error("⚠️ Game session is not initialized.")
        return

    # Append user's message to history immediately
    user_display = st.session_state.get("username")
    if not user_display:
        user_display = "You"
    st.session_state[HISTORY_KEY].append({
        "speaker": user_display,
        "content": user_text,
    })

    # Reset auto-advance flag so agents can start auto-advancing again
    st.session_state[AUTO_ADVANCE_FLAG] = False

    payload = {
        "user_id": st.session_state["user_id"],
        "message": user_text,
    }

    try:
        user_turn_path = GAME_SESSION_USER_TURN_PATH.format(session_id=session_id)
        response = requests.post(
            f"{API_URL}{user_turn_path}",
            json=payload,
            timeout=60,
        )
    except Exception as exc:
        st.error(f"⚠️ Failed to submit your response: {exc}")
        return

    if response.status_code != 200:
        st.error(f"⚠️ Response rejected: {response.text}")
        return

    data = response.json()
    append_messages(data.get("messages", []))
    st.session_state[AWAITING_USER_KEY] = data.get("awaiting_user_input", False)
    st.rerun()


def render_sidebar():
    # Mirrors the chat sidebar; add per-game stats or timers here.
    # for consistency across app
    with st.sidebar:
        st.markdown("### User Session")
        user_display = st.session_state.get("username", st.session_state.get("email", "Player"))
        st.info(f"👤 Logged in as: **{user_display}**")

        if st.button("Logout 🚪"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.success("You have been logged out.")
            st.rerun()


def render_history():
    # renders visual chronological list of all game turns/messages so the user can see 
    # the conversation or actions that have occurred in the session.
    st.markdown("<h2 style='text-align: center;'>CyberAgents Challenge Arena</h2>", unsafe_allow_html=True)
    # st.markdown("### Mission Log")

    if st.button("Clear Mission Log 🧹"):
        st.session_state[HISTORY_KEY] = []
        st.rerun()

    history = st.session_state.get(HISTORY_KEY, [])
    if not history:
        st.info("No turns yet — press *Advance Turn* to let the orchestrator start the game.")
        return

    # Map agent names to emojis
    agent_emojis = {
        "ChallengeAgent": "🕹️",
        "BuddyAgent": "🤝",
        "RewardAgent": "🏆",
        "CriticAgent": "🧐",
    }

    for entry in history:
        speaker = entry.get("speaker", "Agent")
        if speaker is None:
            speaker = "You"
        message = entry.get("content", "")
        emoji = agent_emojis.get(speaker, "")
        with st.container():
            header = f"{emoji} {speaker}:" if emoji else f"{speaker}:"
            st.markdown(f"**{header}**", unsafe_allow_html=True)
            st.text(message)


def render_controls():
    awaiting_input = st.session_state.get(AWAITING_USER_KEY, False)

    if awaiting_input:
        with st.form("game_user_input", clear_on_submit=True):
            user_turn = st.text_area("Your move", placeholder="Type your response for the orchestrator.")
            submitted = st.form_submit_button("Submit Response")

        if submitted:
            submit_user_turn(user_turn)
    else:
        # Show manual advance button for debugging/testing
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("Advance Turn", help="Manual turn advance for testing"):
                st.session_state[AUTO_ADVANCE_FLAG] = False
                advance_turn()
        
        # Auto-advance when not awaiting user input, but only once per rerun
        if not st.session_state.get(AUTO_ADVANCE_FLAG, False):
            st.session_state[AUTO_ADVANCE_FLAG] = True
            
            # Show brief status while processing the next turn
            with col2:
                with st.spinner("Processing next turn..."):
                    time.sleep(0.1)  # Brief delay for visual feedback
                    advance_turn()


def main():
    user_id = ensure_auth()
    init_game_state()
    render_sidebar()
    start_or_resume_session(user_id)
    render_history()
    render_controls()


main()



# '''
# NOTE
# streamlit apps cannot act as true listeners or have entrypoints that the backend
# pushes data into. Its designed for pull-based interactions.
# - Will need a different framework if you want to do this, so instead of changing that
#     we're just gonna kick the backend to advance each turn

# DATA LIFECYCLE
# 1. user auth and session start
#     - user logs in `ensure_auth` checks credentials
#     - `start_or_resume_session` sends POST req to backend to start/resume a game session
#     - backend repsonse with session data (session ID, initial history, etc.) to be stored in st.session_state
# 2. Game Turn: User Input
#     - if backend indicates its users turn, `AWAITING_USER_KEY` is set to True and frontend shows a form
#     - user submits their move, `submit_user_turn(user_text)` sends POST req to backend with user input
#     - backend response with updated game state (messages, whether awaiting user input, etc) which stored in st.session_state
# 3. Game Turn: Agent
#     - if backend indicates its not awaiting user input (`AWAITING_USER_KEY` is False),
#         frontend automatically calls `advance_turn()` to kick backend
#     - `advance_turn()` sends POST req to backend to advance the game
#     - backend repsonds with new message and state, which are stored in st.session_state
# 4. Frontend Reruns and UI updates
#     - after each backend response, st.rerun() is called to refresh the UI
#     - frontend checks the new state and either waits for user input or auto-advances the turn as needed

# So
# - frontend always initiates communication by sending HTTP requests
# - backend processes requests and sends back updated game state
# - frontend updates its state and UI based on backend responses
# - cycle repeats: (user input -> backend update -> frontend update -> agent turn -> back. upd. -> front. upd)

# AWAITING_USER_KEY retrieved each call and upon initialization

# '''
