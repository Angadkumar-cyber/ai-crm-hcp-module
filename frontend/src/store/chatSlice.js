import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../api';
import { setFormData } from './formSlice';

// send the user's message to the LangGraph agent on the backend
export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async (text, { dispatch }) => {
    const res = await api.post('/chat', { message: text });
    if (res.data.form_data) {
      dispatch(setFormData(res.data.form_data)); // ⭐ the AI fills the form here
    }
    return res.data.reply;
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      {
        role: 'info',
        text: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Product-X efficacy, positive sentiment, shared brochure") or ask for help.',
      },
    ],
    loading: false,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state, action) => {
        state.messages.push({ role: 'user', text: action.meta.arg });
        state.loading = true;
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.messages.push({ role: 'ai', text: action.payload });
        state.loading = false;
      })
      .addCase(sendMessage.rejected, (state) => {
        state.messages.push({ role: 'ai', text: '⚠ Could not reach the backend. Is uvicorn running?' });
        state.loading = false;
      });
  },
});

export default chatSlice.reducer;