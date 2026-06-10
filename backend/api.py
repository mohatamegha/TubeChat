from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.rag import load_video, ask_question
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
  title="YouTube Chat API",
  version="1.0.0"
)

app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

# Store current retriever in memory
current_retriever = None

chat_history = {} #dictionary to store chat history for each video, key is video_id and value is list of messages

class VideoRequest(BaseModel):
  video_id: str


class QuestionRequest(BaseModel):
  video_id : str
  question: str


@app.get("/")
def root():
  return {
    "message": "YouTube Chat API Running"
  }


@app.post("/load-video")
def load_video_endpoint(req: VideoRequest):
  global current_retriever
  try:
    current_retriever = load_video(req.video_id)
    if req.video_id not in chat_history:
      chat_history[req.video_id] = []
    return {
      "status": "success",
      "message": "Video loaded successfully"
    }

  except Exception as e:
    raise HTTPException(
      status_code=500,
      detail=str(e)
    )


@app.post("/ask")
def ask_question_endpoint(req: QuestionRequest):
  global current_retriever

  if req.video_id not in chat_history:
    raise HTTPException(
        status_code=400,
        detail="Video not loaded"
    )
  
  if current_retriever is None:
    raise HTTPException(
      status_code=400,
      detail="Load a video first"
    )

  try:
    print(f"Question reached controller: {req.question}") 
    answer = ask_question(
      req.question,
      current_retriever,
      chat_history[req.video_id]
    )

    chat_history[req.video_id].append({
        "role": "user",
        "content": req.question
    })

    chat_history[req.video_id].append({
        "role": "assistant",
        "content": answer
    })

    return {
      "answer": answer
    }

  except Exception as e:
    raise HTTPException(
      status_code=500,
      detail=str(e)
    ) 
  
