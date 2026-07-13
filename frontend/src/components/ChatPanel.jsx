import { useState, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { sendMessage } from '../store/chatSlice';

export default function ChatPanel() {
  const [text, setText] = useState('');
  const { messages, loading } = useSelector((state) => state.chat);
  const dispatch = useDispatch();
  const bottomRef = useRef(null);

  // auto-scroll to the newest message
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = () => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;
    dispatch(sendMessage(trimmed)); // -> backend -> LangGraph agent -> tools
    setText('');
  };

  return (
    <div className="panel chat-panel">
      <div className="chat-header">
        <h3 className="chat-title">🤖 AI Assistant</h3>
        <p className="chat-sub">Log Interaction details here via chat</p>
      </div>

      <div className="chat-messages">
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>{m.text}</div>
        ))}
        {loading && <div className="bubble typing">AI is thinking…</div>}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input-row">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Describe Interaction..."
        />
        <button onClick={handleSend} disabled={loading}>Log</button>
      </div>
    </div>
  );
}