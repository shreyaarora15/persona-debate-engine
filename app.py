import streamlit as st
import time
from ollama import chat
from figures_data import PEOPLE_DATA

light_mode_img= "lightbg.jpg"
dark_mode_img= "darkbg.jpg"
st.markdown(f"""
    <style>
    .theme-image {{
        content: url("{light_mode_img}");
        width: 100%;
        max-width: 600px; 
        border-radius: 10px;
    }}

    [data-theme="dark"] .theme-image {{
        content: url("{dark_mode_img}");
    }}
    </style>
    
    <img class="theme-image" alt="Dynamic Theme Image">
""", unsafe_allow_html=True)

st.set_page_config(page_title="Fun Debate Engine", layout="wide")

st.title("🎭 Multi-Agent Persona Debate Generator")
st.sidebar.header("Configure Debaters")

fig_a = st.sidebar.selectbox("Select Debater 1:", list(PEOPLE_DATA.keys()), index=0)
fig_b = st.sidebar.selectbox("Select Debater 2:", list(PEOPLE_DATA.keys()), index=1)

rounds = st.sidebar.slider("Debate Exchanges:", min_value=1, max_value=4, value=2)

topic = st.text_input("What is the topic of debate?", "Should Humans be infiltrating other planets? Is it the need of the hour?")

def generate_persona_argument(person_name, opponent_name, debate_topic, log):
    persona_info = PEOPLE_DATA[person_name]
 
    system_instruction = f"""
    You are {person_name}. 
    Your background: {persona_info['description']}
    Famous principles/quotes to integrate into your tone and arguments: {', '.join(persona_info['quotes'])}
    
    Task: Debate {opponent_name} fiercely on the topic: '{debate_topic}'.
    Rules: 
    1. Stay completely in-character. Use their unique vocabulary style.
    2. Keep your points structured, brief, and under 3 paragraphs.
    3. Actively react and counter-argue against the latest points mentioned in the chat history.
    4. Do Not repeat arguments or lines once they are mentioned.
    """
    
    try:
        response = chat(
            model="llama3.2:3b",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": f"Here is the active conversation log:\n{log}\n\nProvide your next point or rebuttal:"}
            ]
        )
        return response.message.content
    except Exception as e:
        return f"Error connecting to local engine: {e}"


if st.button("🔥 Run Simulation Engine", use_container_width=True):
    if fig_a == fig_b:
        st.error("Please pick two different figures to initiate a proper debate!")
    else:
        history_transcript = ""
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader(f"🔵 {fig_a}")
            box_a = st.container(border=True)
        with col2:
            st.subheader(f"🔴 {fig_b}")
            box_b = st.container(border=True)
            
    
        for current_round in range(rounds):
            st.toast(f"Processing Round {current_round + 1}...")
            
         
            with col1:
                with st.spinner(f"{fig_a} is thinking..."):
                    reply_a = generate_persona_argument(fig_a, fig_b, topic, history_transcript)
                    box_a.markdown(f"**Round {current_round + 1}**\n\n{reply_a}\n\n---")
                    history_transcript += f"{fig_a}: {reply_a}\n\n"
            
            time.sleep(1.5) 
            
        
            with col2:
                with st.spinner(f"{fig_b} is thinking..."):
                    reply_b = generate_persona_argument(fig_b, fig_a, topic, history_transcript)
                    box_b.markdown(f"**Round {current_round + 1}**\n\n{reply_b}\n\n---")
                    history_transcript += f"{fig_b}: {reply_b}\n\n"
                    
            time.sleep(1.5)
            
        st.success("🎭 Simulation ended.")
        st.button