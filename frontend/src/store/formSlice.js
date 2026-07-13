import { createSlice } from '@reduxjs/toolkit';

const emptyForm = {
  id: null,
  hcp_name: '',
  interaction_type: 'Meeting',
  interaction_date: '',
  topics_discussed: '',
  materials_shared: '',
  samples_distributed: '',
  sentiment: '',
  outcomes: '',
  follow_up_actions: '',
};

const formSlice = createSlice({
  name: 'form',
  initialState: emptyForm,
  reducers: {
    // called when the AI agent returns fresh form data
    setFormData: (state, action) => ({ ...state, ...action.payload }),
    clearForm: () => emptyForm,
  },
});

export const { setFormData, clearForm } = formSlice.actions;
export default formSlice.reducer;