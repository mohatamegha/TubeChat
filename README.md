# YouTube Chat

A Chrome Extension that allows users to chat with any YouTube video using Retrieval-Augmented Generation (RAG).

The extension extracts a video's transcript, converts it to English if required, generates embeddings, stores them in a FAISS vector database, and allows users to ask questions about the video's content in natural language.

## Features

* Chat with any YouTube video
* Supports multilingual transcripts
* Automatic translation to English using Gemini when required
* RAG-based question answering
* Transcript chunking and vector search with FAISS
* Conversational memory for follow-up questions
* FastAPI backend
* Chrome Extension frontend
* Streamlit Web App
* Persistent vector store caching for faster reloads

## Tech Stack

### Backend

* Python
* FastAPI
* LangChain
* Google Gemini
* FAISS
* YouTube Transcript API

### Frontend

* Chrome Extension (Manifest V3)
* HTML
* CSS
* JavaScript

## Architecture

```text
YouTube Video
      ↓
Transcript Extraction
      ↓
Translation (if needed)
      ↓
Text Chunking
      ↓
Embeddings
      ↓
FAISS Vector Store
      ↓
Retrieval
      ↓
Gemini LLM
      ↓
Response
```

## Setup

### Backend

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GOOGLE_API_KEY=your_api_key
```

Run the API:

```bash
uvicorn backend.api:app --reload
```

### Chrome Extension

1. Open `chrome://extensions`
2. Enable Developer Mode
3. Click **Load Unpacked**
4. Select the extension folder
5. Open any YouTube video and start chatting

## Future Improvements

* History-aware retrieval
* Automatic video detection
* Chrome Web Store deployment
* Multi-video support
* Streaming responses
* Better chat persistence

## Demo

Load a YouTube video, build a knowledge base from its transcript, and ask questions in natural language without watching the entire video.
