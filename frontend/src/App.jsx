import { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { MapPin, Plus, MessageSquare, Settings, Send, Sparkles, CloudSun, Newspaper, Menu, X, ShieldCheck, LoaderCircle, Bot, User, ArrowUpRight } from 'lucide-react';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const starters = [
  { icon: CloudSun, title: 'Weather right now', prompt: 'What is the weather in Patna right now?' },
  { icon: Newspaper, title: 'City news', prompt: 'Give me the latest news in Patna.' },
  { icon: MapPin, title: 'Explore my city', prompt: 'What are some interesting places to explore in Patna?' }
];

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [pending, setPending] = useState(null);
  const [busy, setBusy] = useState(false);
  const [sidebar, setSidebar] = useState(true);
  const [sessionId, setSessionId] = useState(() => crypto.randomUUID());
  const bottom = useRef(null);

  useEffect(() => bottom.current?.scrollIntoView({ behavior: 'smooth' }), [messages, pending, busy]);

  async function send(text = input) {
    const value = text.trim();
    if (!value || busy || pending) return;
    setMessages(old => [...old, { role: 'user', content: value }]);
    setInput('');
    setBusy(true);
    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message: value })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not reach CITOWNZ.');
      handleResponse(data);
    } catch (e) {
      setMessages(old => [...old, { role: 'assistant', content: `**Connection error:** ${e.message}\n\nMake sure the FastAPI backend is running.` }]);
    } finally { setBusy(false); }
  }

  function handleResponse(data) {
    if (data.status === 'approval_required') setPending(data.tool);
    else {
      setPending(null);
      setMessages(old => [...old, { role: 'assistant', content: data.reply || 'I could not generate a response.' }]);
    }
  }

  async function decide(approved) {
    if (!pending || busy) return;
    setBusy(true);
    const toolName = pending.name;
    setPending(null);
    setMessages(old => [...old, { role: 'assistant', content: approved ? `Using **${toolName}**…` : `You declined the **${toolName}** tool.` }]);
    try {
      const res = await fetch(`${API}/tool-decision`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, approved })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Tool request failed.');
      handleResponse(data);
    } catch (e) {
      setMessages(old => [...old, { role: 'assistant', content: `**Error:** ${e.message}` }]);
    } finally { setBusy(false); }
  }

  function newChat() {
    setMessages([]); setPending(null); setInput('');
    setSessionId(crypto.randomUUID());
  }

  return <div className="app-shell">
    <aside className={`sidebar ${sidebar ? 'open' : 'closed'}`}>
      <div className="brand"><div className="brand-mark"><MapPin size={19}/></div><span>CITOWNZ</span><button className="icon-btn mobile-close" onClick={() => setSidebar(false)}><X size={18}/></button></div>
      <button className="new-chat" onClick={newChat}><Plus size={17}/> New conversation</button>
      <div className="side-label">YOUR SPACE</div>
      <div className="side-link active"><MessageSquare size={16}/> City assistant</div>
      <div className="side-bottom"><div className="side-link"><Settings size={16}/> Settings</div><div className="profile"><div className="avatar-small">C</div><div><b>CITOWNZ</b><small>Personal city companion</small></div></div></div>
    </aside>
    <main className="main">
      <header className="topbar"><button className="icon-btn" onClick={() => setSidebar(!sidebar)}><Menu size={19}/></button><div className="location-pill"><span className="live-dot"/> CITY INTELLIGENCE <span className="slash">/</span> <MapPin size={13}/> YOUR CITY</div><div className="top-right"><span className="secure"><ShieldCheck size={14}/> Private session</span></div></header>
      <section className="chat-area">
        {messages.length === 0 && !pending ? <div className="welcome">
          <div className="eyebrow"><Sparkles size={13}/> YOUR CITY. YOUR CONVERSATION.</div>
          <div className="hero-icon"><MapPin size={31}/><span/></div>
          <h1>Your city,<br/><em>in conversation.</em></h1>
          <p className="intro">A smarter way to stay in the know. Ask about the weather, catch up on local news, or just explore what’s happening around your city.</p>
          <div className="starter-grid">{starters.map(({icon: Icon, title, prompt}) => <button className="starter" key={title} onClick={() => send(prompt)}><div className="starter-icon"><Icon size={18}/></div><span>{title}</span><ArrowUpRight size={15} className="starter-arrow"/></button>)}</div>
          <div className="hint"><span className="hint-line"/> POWERED BY GEMINI + LIVE CITY DATA <span className="hint-line"/></div>
        </div> : <div className="conversation">{messages.map((m, i) => <div className={`message ${m.role}`} key={i}><div className="message-avatar">{m.role === 'assistant' ? <Bot size={17}/> : <User size={16}/>}</div><div className="message-body"><div className="message-name">{m.role === 'assistant' ? 'CITOWNZ' : 'YOU'}</div><div className="markdown"><ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown></div></div></div>)}
          {pending && <div className="approval"><div className="approval-icon"><ShieldCheck size={20}/></div><div className="approval-copy"><b>Permission required</b><p>CITOWNZ wants to use <strong>{pending.name}</strong>{pending.description ? ` — ${pending.description}` : ''}. Allow this tool to continue?</p><div className="approval-actions"><button className="allow" onClick={() => decide(true)}>Allow tool</button><button className="deny" onClick={() => decide(false)}>Deny</button></div></div></div>}
          {busy && <div className="typing"><LoaderCircle size={16}/> CITOWNZ is thinking…</div>}
          <div ref={bottom}/>
        </div>}
      </section>
      <footer className="composer-wrap"><div className="composer"><textarea value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } }} placeholder="Ask anything about your city…" rows={1}/><button className="send-btn" onClick={() => send()} disabled={!input.trim() || busy || !!pending}><Send size={17}/></button></div><div className="composer-foot"><span><Sparkles size={12}/> CITOWNZ can make mistakes. Verify important information.</span><span>ENTER TO SEND · SHIFT + ENTER FOR NEW LINE</span></div></footer>
    </main>
  </div>;
}