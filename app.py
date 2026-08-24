import streamlit as st
from pathlib import Path

# IMPORTANT: Imports based on your test file setup
from src.agent import Agent
from src.rag.indexer import Indexer
from src.rag.retriever import Retriever

# --- Streamlit Configuration ---
st.set_page_config(page_title="Aster & Row Support", page_icon="")
st.title(" Aster & Row Customer Support")

# --- Initialization (Matches the test fixture exactly) ---
@st.cache_resource
def get_agent():
    """Initialize the indexer, retriever, and agent exactly as your tests do."""
    try:
        indexer = Indexer()
        derived = Path("derived_data")
        knowledge = Path("knowledge-base")
        
        if derived.exists() and (derived / "faiss.index").exists():
            indexer.load_index(derived)
        else:
            indexer.build_index(knowledge, derived)
            
        retriever = Retriever(indexer)
        return Agent(retriever)
    except Exception as e:
        st.error(f"Error initializing the agent: {e}")
        st.stop()

agent = get_agent()

# --- Chat History State ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- User Input ---
if prompt := st.chat_input("Ask about your order or policies..."):
    # Display user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Call your backend agent logic
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = agent.process_message(prompt)
                answer = response["answer"]
                
                # If sources are provided, show them in the UI
                if response.get("sources"):
                    source_names = [f"{s['filename']} - {s['heading']}" for s in response["sources"]]
                    answer += "\n\n*Sources:* " + ", ".join(source_names)

                # Show handoff indicator if triggered
                if response.get("handoff_recommended"):
                    answer += "\n\n⚠️ *Recommendation: Human support may be required for this query.*"

                st.markdown(answer)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.session_state.messages.append({"role": "assistant", "content": f"Error: {e}"})