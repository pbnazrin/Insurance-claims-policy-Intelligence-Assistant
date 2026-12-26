
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(
    page_title="Insurance Intelligence Assistant",
    page_icon="🛡️",
    layout="wide",
)

st.title("Insurance Intelligence Assistant")
st.caption(
    "AI-powered claims and policy intelligence"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View policy sources"):
                for source in message["sources"]:
                    st.markdown(
                        f"**{source.get('source_id', '')}**"
                    )
                    st.markdown(
                        f"Policy: {source.get('policy_name', '')}"
                    )
                    st.caption(
                        f"Document: {source.get('source', '')}"
                    )
                    st.caption(
                        f"Chunk: {source.get('chunk_id', '')}"
                    )

# Chat input
question = st.chat_input(
    "Ask about a claim, policy or documents..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Analysing your request..."):

            try:

                response = requests.post(
                    API_URL,
                    json={"question": question},
                    timeout=300,
                )

                response.raise_for_status()

                result = response.json()

                answer = result.get(
                    "answer",
                    "No answer returned.",
                )

                sources = result.get("sources", [])

                st.markdown(answer)

                st.caption(
                    f"Detected intent: {result.get('intent', 'Unknown')}"
                )

                if sources:
                    with st.expander("View policy sources"):
                        for source in sources:
                            st.markdown(
                                f"**{source.get('source_id', '')}**"
                            )
                            st.markdown(
                                f"Policy: {source.get('policy_name', '')}"
                            )
                            st.caption(
                                f"Document: {source.get('source', '')}"
                            )
                            st.caption(
                                f"Chunk: {source.get('chunk_id', '')}"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                })

            except requests.RequestException:
                st.error(
                    "Unable to connect to the backend. "
                    "Please check whether FastAPI is running."
                )
