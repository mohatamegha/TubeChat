import streamlit as st
from backend.rag import load_video
from backend.rag import ask_question

st.title("YouTube Chatbot")

video_url = st.text_input(
  "Paste YouTube URL"
)

def extract_video_id(url):
  return url.split("v=")[1]

if st.button("Load Video"):
  video_id = extract_video_id(video_url)
  retriever = load_video(video_id)
  st.session_state.retriever = retriever
  st.success("Video Loaded Successfully")

question = st.chat_input(
  "Ask a question"
)


if question:
  answer = ask_question(
    question,
    st.session_state.retriever
  )

  st.write(answer)