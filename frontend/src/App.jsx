import { useState } from "react";
import Chat from "./components/Chat";
import InteractionList from "./components/InteractionList";

function App() {
  const [activeTab, setActiveTab] = useState("chat");

  const tabButtonStyle = (tab) => ({
    padding: "10px 24px",
    border: "none",
    borderBottom: activeTab === tab ? "3px solid #007bff" : "3px solid transparent",
    backgroundColor: "transparent",
    color: activeTab === tab ? "#007bff" : "#666",
    fontWeight: activeTab === tab ? "bold" : "normal",
    cursor: "pointer",
    fontSize: "16px",
  });

  return (
    <div style={{ minHeight: "100vh", backgroundColor: "#f0f2f5" }}>
      <div style={{ backgroundColor: "#fff", borderBottom: "1px solid #ddd", padding: "0 20px" }}>
        <div style={{ maxWidth: "900px", margin: "0 auto", display: "flex", gap: "10px" }}>
          <button style={tabButtonStyle("chat")} onClick={() => setActiveTab("chat")}>
            AI Chat Assistant
          </button>
          <button style={tabButtonStyle("interactions")} onClick={() => setActiveTab("interactions")}>
            Interaction History
          </button>
        </div>
      </div>

      <div style={{ padding: "20px" }}>
        {activeTab === "chat" && <Chat />}
        {activeTab === "interactions" && <InteractionList />}
      </div>
    </div>
  );
}

export default App;