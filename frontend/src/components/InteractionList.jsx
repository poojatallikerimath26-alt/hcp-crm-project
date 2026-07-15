import { useState, useEffect } from "react";
import { getInteractions } from "../api/api";

function InteractionList() {
  const [interactions, setInteractions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchInteractions = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getInteractions();
      setInteractions(data);
    } catch (err) {
      setError("Could not load interactions. Please make sure the backend is running.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInteractions();
  }, []);

  return (
    <div style={{ maxWidth: "900px", margin: "20px auto", fontFamily: "Arial, sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "10px" }}>
        <h2>Interaction History</h2>
        <button
          onClick={fetchInteractions}
          style={{ padding: "8px 16px", borderRadius: "6px", border: "1px solid #007bff", backgroundColor: "#fff", color: "#007bff", cursor: "pointer" }}
        >
          Refresh
        </button>
      </div>

      {loading && <p>Loading interactions...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {!loading && !error && interactions.length === 0 && (
        <p style={{ color: "#888" }}>No interactions logged yet.</p>
      )}

      {!loading && !error && interactions.length > 0 && (
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", backgroundColor: "#fff" }}>
            <thead>
              <tr style={{ backgroundColor: "#007bff", color: "#fff", textAlign: "left" }}>
                <th style={{ padding: "10px" }}>ID</th>
                <th style={{ padding: "10px" }}>HCP Name</th>
                <th style={{ padding: "10px" }}>Type</th>
                <th style={{ padding: "10px" }}>Date</th>
                <th style={{ padding: "10px" }}>Notes</th>
                <th style={{ padding: "10px" }}>Products</th>
                <th style={{ padding: "10px" }}>Sentiment</th>
                <th style={{ padding: "10px" }}>Follow-up</th>
              </tr>
            </thead>
            <tbody>
              {interactions.map((item) => (
                <tr key={item.id} style={{ borderBottom: "1px solid #eee" }}>
                  <td style={{ padding: "10px" }}>{item.id}</td>
                  <td style={{ padding: "10px" }}>{item.hcp_name}</td>
                  <td style={{ padding: "10px" }}>{item.interaction_type}</td>
                  <td style={{ padding: "10px" }}>{item.interaction_date}</td>
                  <td style={{ padding: "10px", maxWidth: "250px" }}>{item.notes}</td>
                  <td style={{ padding: "10px" }}>{item.products_discussed}</td>
                  <td style={{ padding: "10px" }}>
                    <span
                      style={{
                        padding: "4px 10px",
                        borderRadius: "12px",
                        fontSize: "12px",
                        backgroundColor:
                          item.sentiment === "Positive" ? "#d4edda" : item.sentiment === "Negative" ? "#f8d7da" : "#e2e3e5",
                        color:
                          item.sentiment === "Positive" ? "#155724" : item.sentiment === "Negative" ? "#721c24" : "#383d41",
                      }}
                    >
                      {item.sentiment || "N/A"}
                    </span>
                  </td>
                  <td style={{ padding: "10px" }}>{item.follow_up_date || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default InteractionList;