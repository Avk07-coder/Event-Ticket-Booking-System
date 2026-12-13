import { useCallback, useEffect, useMemo, useState } from 'react';
import { Ticket, CalendarDays, MapPin, Search, UserRound, LogOut, LayoutDashboard, ClipboardList, Plus, X, ShieldCheck, Sparkles, Clock3, Armchair, ChevronRight, RefreshCw } from 'lucide-react';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const money = (value) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value);
const dateText = (value) => new Date(value).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' });

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('evently_token') || '');
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('evently_user') || 'null'));
  const [page, setPage] = useState('events');
  const [events, setEvents] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [query, setQuery] = useState({ name: '', venue: '', category: '', min_price: '', max_price: '' });
  const [authOpen, setAuthOpen] = useState(!token);
  const [authMode, setAuthMode] = useState('login');
  const [notice, setNotice] = useState({ text: '', type: '' });
  const [loading, setLoading] = useState(false);
  const [adminOpen, setAdminOpen] = useState(false);

  const request = useCallback(async (path, options = {}) => {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(options.headers || {}) },
    });
    const data = response.status === 204 ? null : await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data?.detail || 'Something went wrong. Please try again.');
    return data;
  }, [token]);

  const flash = (text, type = 'success') => { setNotice({ text, type }); window.setTimeout(() => setNotice({ text: '', type: '' }), 4000); };
  const loadEvents = useCallback(async (filters = null) => {
    if (!token) return;
    setLoading(true);
    try {
      const active = filters || {};
      const params = new URLSearchParams();
      Object.entries(active).forEach(([key, value]) => { if (value !== '' && value != null) params.set(key, value); });
      const path = params.toString() ? `/api/events/search?${params}` : '/api/events';
      setEvents(await request(path));
    } catch (error) { flash(error.message, 'error'); }
    finally { setLoading(false); }
  }, [token, request]);
  const loadBookings = useCallback(async () => {
    try { setBookings(await request('/api/bookings/me')); } catch (error) { flash(error.message, 'error'); }
  }, [request]);

  useEffect(() => { if (token) { loadEvents(); loadBookings(); setAuthOpen(false); } }, [token, loadEvents, loadBookings]);

  const saveSession = (data) => {
    localStorage.setItem('evently_token', data.access_token); localStorage.setItem('evently_user', JSON.stringify(data.user));
    setToken(data.access_token); setUser(data.user); setAuthOpen(false); setPage('events');
  };
  const authenticate = async (form) => {
    try {
      if (authMode === 'register') await request('/api/auth/register', { method: 'POST', body: JSON.stringify({ name: form.name, email: form.email, password: form.password }) });
      const data = await request('/api/auth/login', { method: 'POST', body: JSON.stringify({ email: form.email, password: form.password }) });
      saveSession(data); flash(authMode === 'register' ? 'Your account is ready. Welcome to Evently!' : 'Welcome back!');
    } catch (error) { flash(error.message, 'error'); }
  };
  const logout = () => { localStorage.removeItem('evently_token'); localStorage.removeItem('evently_user'); setToken(''); setUser(null); setEvents([]); setBookings([]); setAuthOpen(true); };

  const book = async (event) => {
    const raw = window.prompt(`How many tickets would you like for ${event.name}?`, '1');
    if (raw === null) return;
    const tickets = Number(raw);
    if (!Number.isInteger(tickets) || tickets < 1) return flash('Enter a whole number of at least 1 ticket.', 'error');
    try { await request(`/api/events/${event.id}/book`, { method: 'POST', body: JSON.stringify({ tickets }) }); flash(`${tickets} ticket(s) booked successfully!`); await loadEvents(); await loadBookings(); }
    catch (error) { flash(error.message, 'error'); }
  };
  const cancel = async (booking) => {
    if (!window.confirm('Cancel this booking? The tickets will be returned to availability.')) return;
    try { await request(`/api/bookings/${booking.id}/cancel`, { method: 'POST' }); flash('Booking cancelled and seats restored.'); await loadBookings(); await loadEvents(); }
    catch (error) { flash(error.message, 'error'); }
  };

  const categories = ['All events', 'concert', 'conference', 'sports', 'theatre'];
  const heroCount = useMemo(() => events.length.toString().padStart(2, '0'), [events.length]);
  if (!token || authOpen) return <AuthScreen mode={authMode} setMode={setAuthMode} onSubmit={authenticate} notice={notice} />;

  return <div className="app-shell">
    <header className="topbar"><a className="brand" href="#top" onClick={() => setPage('events')}><span className="brand-mark"><Ticket size={21}/></span><span>evently<span className="brand-dot">.</span></span></a>
      <nav className="nav-links"><button className={page === 'events' ? 'nav-link active' : 'nav-link'} onClick={() => setPage('events')}><LayoutDashboard size={16}/> Discover</button><button className={page === 'bookings' ? 'nav-link active' : 'nav-link'} onClick={() => { setPage('bookings'); loadBookings(); }}><ClipboardList size={16}/> My bookings</button>{user?.role === 'admin' && <button className="nav-link" onClick={() => setAdminOpen(true)}><Plus size={16}/> Add event</button>}</nav>
      <div className="user-area"><span className="user-avatar">{user?.name?.charAt(0)?.toUpperCase() || 'U'}</span><span className="user-name">{user?.name?.split(' ')[0]}</span>{user?.role === 'admin' && <span className="admin-pill"><ShieldCheck size={12}/> Admin</span>}<button className="icon-button" title="Log out" onClick={logout}><LogOut size={17}/></button></div>
    </header>
    {notice.text && <div className={`toast ${notice.type}`}>{notice.text}</div>}
    <main className="main-content" id="top">
      {page === 'events' ? <>
        <section className="hero"><div className="hero-copy"><div className="eyebrow"><Sparkles size={14}/> MAKE ROOM FOR MEMORIES</div><h1>Find your next<br/><span>great experience.</span></h1><p>Discover the events worth showing up for. Your next story starts here.</p><button className="hero-cta" onClick={() => document.getElementById('event-list')?.scrollIntoView({ behavior: 'smooth' })}>Explore events <ChevronRight size={17}/></button></div><div className="hero-art"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="hero-ticket"><div className="ticket-top"><span>ADMIT ONE</span><Ticket size={22}/></div><div className="ticket-lines"><b>LIVE YOUR</b><b>BEST NIGHT.</b></div><div className="ticket-bottom"><span>GOOD TIMES AHEAD</span><span>EVT—2026</span></div></div><div className="floating-note note-one"><span className="note-icon">♫</span><span><b>Live music</b><small>Feel every beat</small></span></div><div className="floating-note note-two"><span className="note-icon note-orange">✦</span><span><b>Unforgettable</b><small>Moments await</small></span></div></div><div className="hero-stat"><strong>{heroCount}</strong><span>UPCOMING EVENTS<br/>TO EXPLORE</span></div></section>
        <section className="events-section" id="event-list"><div className="section-heading"><div><div className="eyebrow dark">CURATED FOR YOU</div><h2>Upcoming events<span className="heading-period">.</span></h2><p>Pick a date. Bring your people. Make it count.</p></div><div className="event-count"><span>{events.length}</span> events found</div></div>
          <div className="filter-panel"><div className="search-field"><Search size={18}/><input placeholder="Search events or venues..." value={query.name} onChange={e => setQuery({ ...query, name: e.target.value })} onKeyDown={e => e.key === 'Enter' && loadEvents(query)}/></div><input className="filter-input" placeholder="Venue" value={query.venue} onChange={e => setQuery({ ...query, venue: e.target.value })}/><select className="filter-input" value={query.category} onChange={e => { const next = { ...query, category: e.target.value }; setQuery(next); loadEvents(next); }}><option value="">All categories</option>{categories.slice(1).map(c => <option key={c} value={c}>{c[0].toUpperCase()+c.slice(1)}</option>)}</select><input className="filter-input price-input" type="number" min="0" placeholder="Min ₹" value={query.min_price} onChange={e => setQuery({ ...query, min_price: e.target.value })}/><input className="filter-input price-input" type="number" min="0" placeholder="Max ₹" value={query.max_price} onChange={e => setQuery({ ...query, max_price: e.target.value })}/><button className="filter-button" onClick={() => loadEvents(query)}><Search size={16}/> Search</button><button className="reset-button" title="Reset filters" onClick={() => { const empty = { name:'', venue:'', category:'', min_price:'', max_price:'' }; setQuery(empty); loadEvents(empty); }}><RefreshCw size={16}/></button></div>
          {loading ? <div className="empty-state"><div className="spinner"/>Finding experiences...</div> : events.length ? <div className="event-grid">{events.map((event, index) => <EventCard key={event.id} event={event} index={index} onBook={book} isAdmin={user?.role === 'admin'} onAdmin={async (action, item) => { try { if (action === 'delete') { if (!window.confirm(`Delete ${item.name}?`)) return; await request(`/api/events/${item.id}`, { method:'DELETE' }); flash('Event deleted.'); } else if (action === 'seats') { const seats = Number(window.prompt('How many seats should be added?', '50')); if (!Number.isInteger(seats) || seats < 1) return flash('Enter a whole number greater than zero.', 'error'); await request(`/api/events/${item.id}/add-seats`, { method:'POST', body:JSON.stringify({seats}) }); flash('Seats added successfully.'); } else { const name = window.prompt('Event name', item.name); if (name === null) return; const venue = window.prompt('Venue', item.venue); if (venue === null) return; const price = Number(window.prompt('Ticket price (₹)', String(item.ticket_price))); if (!Number.isFinite(price) || price < 0) return flash('Enter a valid ticket price.', 'error'); await request(`/api/events/${item.id}`, { method:'PUT', body:JSON.stringify({name, venue, ticket_price:price}) }); flash('Event updated successfully.'); } await loadEvents(); } catch(error) { flash(error.message, 'error'); } }}/>)}</div> : <div className="empty-state"><div className="empty-icon"><Ticket size={28}/></div><h3>No events found</h3><p>Try changing your filters, or check back soon for new experiences.</p><button className="secondary-button" onClick={() => { setQuery({ name:'', venue:'', category:'', min_price:'', max_price:'' }); loadEvents({}); }}>Clear filters</button></div>}
        </section>
      </> : <section className="bookings-section"><div className="eyebrow dark">YOUR PLANS, ALL IN ONE PLACE</div><h2>My bookings<span className="heading-period">.</span></h2><p className="section-subtitle">All the experiences you have reserved.</p>{bookings.length ? <div className="booking-list">{bookings.map(b => <div className="booking-row" key={b.id}><div className="booking-date"><CalendarDays size={20}/><span>{new Date(b.event.starts_at).toLocaleDateString('en-IN',{day:'2-digit',month:'short'})}</span></div><div className="booking-info"><h3>{b.event.name}</h3><p><MapPin size={14}/>{b.event.venue} <span>·</span> {dateText(b.event.starts_at)}</p><small>Booking #{b.id} · {b.tickets} ticket(s) · {money(b.total_price)}</small></div><div className="booking-actions"><span className={`status ${b.status}`}>{b.status}</span>{b.status === 'confirmed' && new Date(b.event.starts_at) > new Date() && <button className="cancel-button" onClick={() => cancel(b)}>Cancel booking</button>}</div></div>)}</div> : <div className="empty-state"><div className="empty-icon"><ClipboardList size={28}/></div><h3>No bookings yet</h3><p>Your next great experience is just around the corner.</p><button className="primary-button" onClick={() => setPage('events')}>Explore events</button></div>}</section>}
    </main>
    <footer className="footer"><a className="brand footer-brand" href="#top"><span className="brand-mark"><Ticket size={18}/></span><span>evently<span className="brand-dot">.</span></span></a><span>Made for moments that matter.</span><span>© 2026 Evently</span></footer>
    {adminOpen && <AdminModal onClose={() => setAdminOpen(false)} request={request} onSaved={() => { setAdminOpen(false); loadEvents(); flash('Event created successfully.'); }} onError={e => flash(e.message,'error')}/>}
  </div>;
}

function EventCard({ event, index, onBook, isAdmin, onAdmin }) {
  const expired = new Date(event.starts_at) <= new Date();
  const soldOut = event.seats_available < 1;
  const themes = ['purple', 'orange', 'blue', 'green'];
  return <article className="event-card"><div className={`event-visual ${themes[index % themes.length]}`}><div className="visual-glow"/><span className="category-tag">{event.category}</span><div className="visual-symbol">{event.category.toLowerCase().includes('sport') ? '✦' : event.category.toLowerCase().includes('theatre') ? '◈' : event.category.toLowerCase().includes('conference') ? '⌘' : '♫'}</div><span className="event-code">{event.event_code}</span></div><div className="event-card-body"><h3>{event.name}</h3>{event.description && <p className="event-description">{event.description}</p>}<div className="event-meta"><span><CalendarDays size={15}/>{dateText(event.starts_at)}</span><span><MapPin size={15}/>{event.venue}</span><span><Armchair size={15}/>{event.seats_available} seats left</span></div><div className="event-card-bottom"><div className="price"><strong>{money(event.ticket_price)}</strong><small> / ticket</small></div><button className="book-button" disabled={soldOut || expired} onClick={() => onBook(event)}>{soldOut ? 'Sold out' : expired ? 'Started' : 'Book tickets'} <ChevronRight size={16}/></button></div>{isAdmin && <div className="admin-card-actions"><button onClick={() => onAdmin('edit',event)}>Edit</button><button onClick={() => onAdmin('seats',event)}>Add seats</button><button onClick={() => onAdmin('delete',event)}>Delete</button></div>}</div></article>;
}

function AuthScreen({ mode, setMode, onSubmit, notice }) {
  const [form, setForm] = useState({ name:'', email:'', password:'' });
  const [busy, setBusy] = useState(false);
  const submit = async e => { e.preventDefault(); setBusy(true); await onSubmit(form); setBusy(false); };
  return <div className="auth-page"><div className="auth-left"><a className="brand auth-brand" href="#"><span className="brand-mark"><Ticket size={21}/></span><span>evently<span className="brand-dot">.</span></span></a><div className="auth-message"><div className="eyebrow"><Sparkles size={14}/> YOUR NEXT STORY STARTS HERE</div><h1>Collect moments.<br/><span>Not things.</span></h1><p>From front-row nights to ideas that change everything. Find the events that move you.</p><div className="auth-decoration"><div className="deco-circle">♫</div><div className="deco-line"/><div className="deco-label">LIVE A LITTLE MORE.</div></div></div><div className="auth-foot">Discover · Book · Experience</div></div><div className="auth-right"><div className="auth-form-wrap"><div className="mobile-brand"><span className="brand-mark"><Ticket size={20}/></span> evently.</div><div className="form-kicker">{mode === 'login' ? 'WELCOME BACK' : 'JOIN THE EXPERIENCE'}</div><h2>{mode === 'login' ? 'Good to see you.' : 'Create your account.'}</h2><p className="form-subtitle">{mode === 'login' ? 'Sign in to pick up where the fun begins.' : 'A world of experiences is one step away.'}</p>{notice.text && <div className={`form-notice ${notice.type}`}>{notice.text}</div>}<form onSubmit={submit}>{mode === 'register' && <label>Full name<input required minLength="2" placeholder="Your name" value={form.name} onChange={e => setForm({...form,name:e.target.value})}/></label>}<label>Email address<input required type="email" placeholder="you@example.com" value={form.email} onChange={e => setForm({...form,email:e.target.value})}/></label><label>Password<input required minLength="8" type="password" placeholder="At least 8 characters" value={form.password} onChange={e => setForm({...form,password:e.target.value})}/></label><button className="auth-submit" disabled={busy}>{busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'} <ChevronRight size={17}/></button></form><div className="auth-switch">{mode === 'login' ? "Don't have an account?" : 'Already have an account?'} <button onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'Create one' : 'Sign in'}</button></div><div className="auth-security"><ShieldCheck size={15}/> Your account and bookings are protected.</div></div></div></div>;
}

function AdminModal({ onClose, request, onSaved, onError }) {
  const [form, setForm] = useState({ event_code:'', name:'', venue:'', category:'concert', description:'', starts_at:'', ticket_price:'', seats_available:'' });
  const submit = async e => { e.preventDefault(); try { await request('/api/events', { method:'POST', body:JSON.stringify({...form, starts_at:new Date(form.starts_at).toISOString(), ticket_price:Number(form.ticket_price), seats_available:Number(form.seats_available)}) }); onSaved(); } catch (error) { onError(error); } };
  return <div className="modal-backdrop" onMouseDown={e => e.target === e.currentTarget && onClose()}><div className="admin-modal"><div className="modal-heading"><div><div className="eyebrow dark">ADMIN WORKSPACE</div><h2>Create an event</h2></div><button className="icon-button" onClick={onClose}><X size={20}/></button></div><form onSubmit={submit} className="admin-form"><label>Event code<input required placeholder="EVT-2026-01" value={form.event_code} onChange={e=>setForm({...form,event_code:e.target.value})}/></label><label>Event name<input required placeholder="Event name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/></label><label>Venue<input required placeholder="Venue" value={form.venue} onChange={e=>setForm({...form,venue:e.target.value})}/></label><label>Category<select value={form.category} onChange={e=>setForm({...form,category:e.target.value})}><option value="concert">Concert</option><option value="conference">Conference</option><option value="sports">Sports</option><option value="theatre">Theatre</option></select></label><label className="full-field">Description<textarea rows="2" placeholder="Tell people what to expect..." value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></label><label>Date & time<input required type="datetime-local" value={form.starts_at} onChange={e=>setForm({...form,starts_at:e.target.value})}/></label><label>Ticket price (₹)<input required min="0" type="number" value={form.ticket_price} onChange={e=>setForm({...form,ticket_price:e.target.value})}/></label><label>Available seats<input required min="0" type="number" value={form.seats_available} onChange={e=>setForm({...form,seats_available:e.target.value})}/></label><div className="modal-actions"><button type="button" className="secondary-button" onClick={onClose}>Cancel</button><button className="primary-button" type="submit">Create event <Plus size={16}/></button></div></form></div></div>;
}
