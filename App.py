
import os

import streamlit as st
from langchain_google_genai import GoogleGenerativeAI
from tavily import TavilyClient

st.set_page_config(page_title="AI Search Chatbot", page_icon="🤖")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AQ.Ab8RN6KOHkUVeiJAKz8upNLc44cbzjGoGs6BY7DixDkfiQjCsQ")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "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")


@st.cache_resource
def get_model():
    return GoogleGenerativeAI(api_key=GEMINI_API_KEY, model="gemini-flash-latest")


@st.cache_resource
def get_tavily_client():
    return TavilyClient(api_key=TAVILY_API_KEY)


def normalize_text(value):
    if value is None:
        return ""
    if hasattr(value, "text"):
        return str(value.text).strip()
    return str(value).strip()


st.title("AI Search Chatbot")
st.write("Ask a question and the app will decide whether it needs an internet search.")

user = st.text_input("Enter a prompt:", placeholder="Ask anything here...")

if st.button("Ask", use_container_width=True):
    if not user.strip():
        st.warning("Please enter a prompt.")
    else:
        model = get_model()
        classification_prompt = f"""
        You are a chatbot that has access to the internet.
        Based on the question, if it requires internet, return exactly "internet".
        Otherwise, return exactly "general".
        User query: {user}
        """

        decision = normalize_text(model.invoke(classification_prompt)).lower()

        if "internet" in decision:
            client = get_tavily_client()
            search_result = client.search(user)

            answer_prompt = f"""
            For the following question, the result from the internet has been attached.
            Based on the result and the question, generate a response to the user.
            Question: {user}
            Internet result: {search_result}
            """

            answer = normalize_text(model.invoke(answer_prompt))
            st.success("Answer")
            st.write(answer)

            with st.expander("View search results"):
                st.json(search_result)
        else:
            general_prompt = f"""
            You are a helpful chatbot. Give a clear answer to the user.
            User query: {user}
            """

            answer = normalize_text(model.invoke(general_prompt))
            st.success("Answer")
            st.write(answer)

