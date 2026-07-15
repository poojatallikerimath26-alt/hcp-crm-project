import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { addUserMessage, addBotMessage, setLoading } from "../redux/chatSlice";
import { sendChatMessage } from "../api/api";

function Chat() {
  const [input, setInput] = useState("");
  const dispatch = useDispatch();
  const { messages, loading } = useSelector((state) => state.chat);

  const handleSend = async () => {
    if (!input.trim()) return;

    dispatch(addUserMessage(input));
    dispatch(setLoading(true));
    const userMessage = input;
    setInput("");

    try {
      const data = await sendChatMessage(userMessage);
      dispatch(addBotMessage(data.response));
    } catch (error) {
      dispatch(addBotMessage("Error: Could not reach the server. Please make sure the backend is running."));
    } finally {
      dispatch(setLoading(false));
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter") {
      handleSend();
    }
  };

  return (
    <div style={{ maxWidth: "600px", margin: "40px auto", fontFamily: "Arial, sans-serif" }}>
      <h2>HCP CRM Assistant</h2>
      <div
        style={{
          border: "1px solid #ccc",
          borderRadius: "8px",
          height: "400px",
          overflowY: "auto",
          padding: "10px",
          marginBottom: "10px",
          backgroundColor: "#f9f9f9",
        }}
      >
        {messages.length === 0 && (
          <p style={{ color: "#888" }}>Ask me about HCP interactions, e.g. "Log a visit with Dr. Mehta" or "Show me Dr. Mehta's history"</p>
        )}
        {messages.map((msg, index) => (
          <div
            key={index}
            style={{
              textAlign: msg.sender === "user" ? "right" : "left",
              margin: "8px 0",
            }}
          >
            <span
              style={{
                display: "inline-block",
                padding: "8px 12px",
                borderRadius: "12px",
                backgroundColor: msg.sender === "user" ? "#007bff" : "#e0e0e0",
                color: msg.sender === "user" ? "#fff" : "#000",
                maxWidth: "80%",
                whiteSpace: "pre-wrap",
              }}
            >
              {msg.text}
            </span>
          </div>
        ))}
        {loading && <p style={{ color: "#888" }}>Assistant is typing...</p>}
      </div>
      <div style={{ display: "flex", gap: "8px" }}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="Type a message..."
          style={{ flex: 1, padding: "10px", borderRadius: "6px", border: "1px solid #ccc" }}
        />
        <button
          onClick={handleSend}
          style={{ padding: "10px 20px", borderRadius: "6px", border: "none", backgroundColor: "#007bff", color: "#fff", cursor: "pointer" }}
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default Chat;