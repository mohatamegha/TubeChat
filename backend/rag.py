import os

from dotenv import load_dotenv
load_dotenv()

from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
## Step 1a - Indexing (Document Ingestion)
# Converting texts into English (if translation not available) before adding it to db
def translate_to_english(text):
    return text #returning the original text for debugging purposes. Not need multilingual support for now. 

    # prompt = f"""
    #   Translate the following text to English.
    #   Rules:
    #   1. Preserve meaning.
    #   2. Do not summarize.
    #   3. Do not add explanations.
    #   4. Return only the translation.

    #   Text:
    #   {text}
    # """
    # response = llm.invoke(prompt)

    # return response.content

def get_transcript(video_id): #get the transcripts of the video using youtube-transcript-api, and translate it to english if needed
  # video_id = "dQw4w9WgXcQ" #the video that we want to fetch the transcript for
  api = YouTubeTranscriptApi()

  try:
      #get a list of all transcripts available
      transcript_list = api.list(video_id)
      print("Available transcripts:")
      for t in transcript_list:
          print(t.language, t.language_code)
      # Pick the first available transcript, since transcript_list is an iterable, this is the way to
      # fetch the 0th object w/o converting it into a list
      transcript = next(iter(transcript_list))
      # print(transcript)
      text=""
      if transcript.language_code != "en":

          # Use YouTube's translation if available
          if transcript.is_translatable:
              print("Translating transcript to English...")
              transcript = transcript.translate("en")

          else:
              print("Transcript is not translatable by YouTube")
              print("Using Gemini translation...")
              fetched = transcript.fetch()
              original_text = " ".join(chunk.text for chunk in fetched)
              text = translate_to_english(original_text)

      else: #language is already english
        fetched = transcript.fetch()
        # print(fetched)
        # Flatten it to plain text
        text = " ".join(chunk.text for chunk in fetched)

      print(text)

  except Exception as e:
      print(e)
  return text
  

def build_vector_store(text): #build a vector store from the transcript text and return the vector store
  ## Step 1b - Indexing (Text Splitting)
  splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
  chunks = splitter.create_documents([text])

  len(chunks)

  ##Step 1c & 1d - Indexing (Embedding Generation and Storing in Vector Store)

  embeddings = GoogleGenerativeAIEmbeddings(model=("gemini-embedding-2"))
  vector_store = FAISS.from_documents(chunks, embeddings)
  
  return vector_store

## Step 2 - Retrieval
def create_retriever(vector_store): #create a retriever from the vector store and return the retriever
  retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 4})
  return retriever


## Step 3 - Augmentation
def ask_question(question, retriever, history): #ask a question, retrieve relevant documents using the retriever, and generate an answer using the retrieved documents as context
  history_text = "\n".join(
    [
        f"{msg['role']}: {msg['content']}"
        for msg in history
    ]
  )
  retrieved_docs = retriever.invoke(question) #the retriever has an invoke method that takes in a question and returns the relevant documents from the vector store
  context_text = "\n\n".join(doc.page_content for doc in retrieved_docs)
  prompt = PromptTemplate(
      template="""
        You are a helpful assistant.
        Previous Conversation:
        {history}

        Answer ONLY from the provided transcript context.
        The transcript may be in any language.
        Always answer in English.
        If the context is insufficient, just say "I don't have enough information to know that."
        {context}
        Question: {question}
      """,
      input_variables = ['context', 'question','history']
  )

  final_prompt = prompt.invoke({"context": context_text, "question": question, "history": history_text})

  ## Step 4 - Generation
  llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0.2)

  response = llm.invoke(final_prompt)

  return response.content


def load_video(video_id):
    embeddings = GoogleGenerativeAIEmbeddings(
      model="gemini-embedding-2"
    )
    faiss_path = f"vectorstores/{video_id}"
    # Check if FAISS already exists
    if os.path.exists(faiss_path):
      print("Loading existing vector store...")
      vector_store = FAISS.load_local(
        faiss_path,
        embeddings,
        allow_dangerous_deserialization=True
      )
    else:
      text = get_transcript(video_id)
      vector_store = build_vector_store(text)
      vector_store.save_local(faiss_path)
    retriever = create_retriever(vector_store)
    return retriever



# retriever = load_video(
#   "J5_-l7WIO_w"
# )

# answer = ask_question(
#   "What is the video about?",
#   retriever
# )

# print(answer)