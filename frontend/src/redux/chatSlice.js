import { createSlice } from "@reduxjs/toolkit";

const chatSlice = createSlice({
  name: "chat",
  initialState: {
    messages: [],
    loading: false,
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ sender: "user", text: action.payload });
    },
    addBotMessage: (state, action) => {
      state.messages.push({ sender: "bot", text: action.payload });
    },
    setLoading: (state, action) => {
      state.loading = action.payload;
    },
  },
});

export const { addUserMessage, addBotMessage, setLoading } = chatSlice.actions;
export default chatSlice.reducer;