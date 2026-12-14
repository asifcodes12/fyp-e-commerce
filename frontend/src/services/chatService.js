// Service: sirf Python RAG chatbot se baat karna.
import axios from 'axios';
import { RAG_URL } from '../config.js';
export async function sendChatMessage(message) {
  const { data } = await axios.post(`${RAG_URL}/chat`, { message }, { timeout: 12000 });
  return data.answer || 'Sorry, I could not get an answer. Please try again.';
}
