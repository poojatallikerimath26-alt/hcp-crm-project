import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:8000";

export const sendChatMessage = async (message) => {
  const response = await axios.post(`${API_BASE_URL}/chat`, { message });
  return response.data;
};

export const getInteractions = async () => {
  const response = await axios.get(`${API_BASE_URL}/interactions`);
  return response.data;
};

export const createInteraction = async (data) => {
  const response = await axios.post(`${API_BASE_URL}/interactions`, data);
  return response.data;
};

export const updateInteraction = async (id, data) => {
  const response = await axios.put(`${API_BASE_URL}/interactions/${id}`, data);
  return response.data;
};