let currentVideoId = null;

const status = document.getElementById("status");

document
  .getElementById("loadBtn")
  .addEventListener("click", loadVideo);

document
  .getElementById("askBtn")
  .addEventListener("click", askQuestion);

document.addEventListener(
    "DOMContentLoaded",
    loadChat
);

async function loadVideo() {

  status.textContent = "Finding current video...";

  const tabs = await chrome.tabs.query({
    active: true,
    currentWindow: true
  });

  const url = tabs[0].url;

  const urlObj = new URL(url);

  const videoId = urlObj.searchParams.get("v");

  if (!videoId) {
      status.textContent =
        "Not a YouTube watch page.";
      return;
  }
  const oldVideoId = currentVideoId;
  currentVideoId = videoId;


  if (oldVideoId && oldVideoId !== videoId) { //if we are loading a new video, clear the old chat history
    await chrome.storage.local.remove("chat");
    document.getElementById(
      "chat-container"
    ).innerHTML = "";
  }

  status.textContent = "Loading transcript and building knowledge base...";

  try {

    const response = await fetch(
      "http://127.0.0.1:8000/load-video",
      {
        method: "POST",
        headers: {
          "Content-Type":
            "application/json"
        },
        body: JSON.stringify({
          video_id: videoId
        })
      }
    );

    const data = await response.json();

    status.textContent = "Video loaded successfully";

  } catch (err) {

    status.textContent = "Failed to load video";

    console.error(err);
  }
}

function addMessage(text, sender) {
    const chat = document.getElementById("chat-container");
    const div = document.createElement("div");

    div.className = sender === "user" ? "user-message" : "bot-message";
    div.textContent = text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

async function saveMessage(text, sender) {
  const result = await chrome.storage.local.get("chat");
  const chat = result.chat || [];
  chat.push({sender, text});
  await chrome.storage.local.set({chat});
}

async function loadChat() {
  const chatContainer = document.getElementById("chat-container"); //get the container which shows chat history
  chatContainer.innerHTML = ""; //clear previous chat history
  const result = await chrome.storage.local.get("chat");
  const chat = result.chat || [];

  chat.forEach(msg => addMessage(msg.text, msg.sender));
}

async function askQuestion() {
  console.log("Ask question function called");
  const question = document.getElementById("question").value;
  if (!question) return;

  console.log("Question: ", question);
  console.log("Current video id: ", currentVideoId);

  status.textContent = "Thinking...";

  addMessage(question, "user");
  await saveMessage(question, "user");
  try {
    const response = await fetch(
      "http://127.0.0.1:8000/ask",
      {
        method: "POST",
        headers: {
          "Content-Type":"application/json"
        },
        body: JSON.stringify({
          video_id: currentVideoId,
          question: question
        })
      }
    );

    const data = await response.json();

    console.log(data);

    // status.textContent = "";

    // alert(JSON.stringify(data));

    addMessage(data.answer[0].text, "bot");
    await saveMessage(data.answer[0].text, "bot");

  } catch (err) {

    status.textContent = "Error while fetching answer";

    console.error(err);
  }
}