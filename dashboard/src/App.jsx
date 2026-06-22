import { useState, useEffect, useRef } from 'react'
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts'

const API = 'http://localhost:8000/api'

const COLORS = ['#6366f1', '#22d3ee', '#22c55e', '#f59e0b', '#f43f5e', '#a78bfa']

const fmt = (n) => n >= 1000000
  ? `$${(n / 1000000).toFixed(2)}M`
  : n >= 1000 ? `$${(n / 1000).toFixed(1)}k` : `$${n.toFixed(0)}`

const s = (obj) => Object.fromEntries(
  Object.entries(obj).map(([k, v]) => [k, typeof v === 'string' ? v : v])
)

// ── shared styles ─────────────────────────────────────────────────────────────
const card = {
  background: 'var(--surface)',
  border: '1px solid var(--border)',
  borderRadius: 'var(--radius)',
  padding: '20px 24px',
}

function useFetch(url) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    fetch(url).then(r => r.json()).then(d => { setData(d); setLoading(false) })
      .catch(() => setLoading(false))
  }, [url])
  return { data, loading }
}

// ── KPI card ──────────────────────────────────────────────────────────────────
function KpiCard({ label, value, sub, color = 'var(--accent)' }) {
  return (
    <div style={{ ...card, flex: 1, minWidth: 180 }}>
      <div style={{ fontSize: 13, color: 'var(--muted)', marginBottom: 8 }}>{label}</div>
      <div style={{ fontSize: 28, fontWeight: 700, color, letterSpacing: '-0.5px' }}>{value}</div>
      {sub && <div style={{ fontSize: 12, color: 'var(--muted)', marginTop: 4 }}>{sub}</div>}
    </div>
  )
}

// ── chart wrapper ─────────────────────────────────────────────────────────────
function ChartCard({ title, children, style }) {
  return (
    <div style={{ ...card, ...style }}>
      <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 16, color: 'var(--text)' }}>{title}</div>
      {children}
    </div>
  )
}

// ── custom tooltip ─────────────────────────────────────────────────────────────
function CustomTooltip({ active, payload, label, formatter }) {
  if (!active || !payload?.length) return null
  return (
    <div style={{ background: 'var(--surface2)', border: '1px solid var(--border)', borderRadius: 8, padding: '8px 12px', fontSize: 13 }}>
      {label && <div style={{ color: 'var(--muted)', marginBottom: 4 }}>{label}</div>}
      {payload.map((p, i) => (
        <div key={i} style={{ color: p.color || 'var(--text)' }}>
          {p.name}: <strong>{formatter ? formatter(p.value) : p.value}</strong>
        </div>
      ))}
    </div>
  )
}

// ── chat bubble ───────────────────────────────────────────────────────────────
function ChatBubble({ role, content }) {
  const isUser = role === 'user'
  return (
    <div style={{ display: 'flex', justifyContent: isUser ? 'flex-end' : 'flex-start', marginBottom: 12 }}>
      {!isUser && (
        <div style={{ width: 28, height: 28, borderRadius: '50%', background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 13, marginRight: 8, flexShrink: 0, marginTop: 2 }}>
          ✦
        </div>
      )}
      <div style={{
        maxWidth: '75%',
        background: isUser ? 'var(--accent)' : 'var(--surface2)',
        border: `1px solid ${isUser ? 'transparent' : 'var(--border)'}`,
        borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
        padding: '10px 14px',
        fontSize: 14,
        lineHeight: 1.6,
        whiteSpace: 'pre-wrap',
        color: 'var(--text)',
      }}>
        {content}
      </div>
    </div>
  )
}

// ── main app ──────────────────────────────────────────────────────────────────
export default function App() {
  const { data: kpis } = useFetch(`${API}/kpis`)
  const { data: monthly } = useFetch(`${API}/monthly-revenue`)
  const { data: categories } = useFetch(`${API}/category-breakdown`)
  const { data: topProducts } = useFetch(`${API}/top-products?n=8`)
  const { data: monthlyOrders } = useFetch(`${API}/monthly-orders`)

  const [activeTab, setActiveTab] = useState('dashboard')
  const [apiKey, setApiKey] = useState('')
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hi! Ask me anything about Adriatica sales — revenue, top products, trends by category, and more.' }
  ])
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const chatEndRef = useRef(null)

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function sendMessage(e) {
    e.preventDefault()
    if (!input.trim() || !apiKey || sending) return
    const userMsg = { role: 'user', content: input.trim() }
    const newMessages = [...messages, userMsg]
    setMessages(newMessages)
    setInput('')
    setSending(true)
    try {
      const apiMessages = newMessages.filter(m => m.role !== 'system').map(m => ({
        role: m.role, content: m.content
      }))
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: apiMessages, api_key: apiKey }),
      })
      const data = await res.json()
      setMessages(prev => [...prev, { role: 'assistant', content: data.reply || data.detail || 'Error' }])
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Connection error. Is the API server running?' }])
    }
    setSending(false)
  }

  const nav = ['dashboard', 'ai chat']

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      {/* sidebar */}
      <aside style={{
        width: 220, flexShrink: 0,
        background: 'var(--surface)',
        borderRight: '1px solid var(--border)',
        display: 'flex', flexDirection: 'column',
        padding: '24px 0',
      }}>
        <div style={{ padding: '0 20px 24px', borderBottom: '1px solid var(--border)' }}>
          <div style={{ fontSize: 11, letterSpacing: 2, color: 'var(--muted)', textTransform: 'uppercase', marginBottom: 6 }}>Adriatica</div>
          <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--text)' }}>Sales Hub</div>
        </div>
        <nav style={{ padding: '16px 12px', flex: 1 }}>
          {nav.map(tab => (
            <button key={tab} onClick={() => setActiveTab(tab)} style={{
              display: 'flex', alignItems: 'center', gap: 10,
              width: '100%', padding: '10px 12px',
              background: activeTab === tab ? 'var(--surface2)' : 'transparent',
              border: activeTab === tab ? '1px solid var(--border)' : '1px solid transparent',
              borderRadius: 8, cursor: 'pointer',
              color: activeTab === tab ? 'var(--text)' : 'var(--muted)',
              fontSize: 14, fontWeight: activeTab === tab ? 600 : 400,
              marginBottom: 4, textAlign: 'left',
              transition: 'all 0.15s',
            }}>
              <span>{tab === 'dashboard' ? '📊' : '🤖'}</span>
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </nav>
        <div style={{ padding: '16px 20px', borderTop: '1px solid var(--border)', fontSize: 12, color: 'var(--muted)' }}>
          Jul 2024 – Jun 2025<br />
          <span style={{ color: 'var(--green)' }}>● Live data</span>
        </div>
      </aside>

      {/* main */}
      <main style={{ flex: 1, overflow: 'auto', padding: '28px 32px' }}>

        {activeTab === 'dashboard' && (
          <>
            <div style={{ marginBottom: 24 }}>
              <h1 style={{ fontSize: 24, fontWeight: 700, color: 'var(--text)', letterSpacing: '-0.5px' }}>
                Sales Dashboard
              </h1>
              <p style={{ color: 'var(--muted)', fontSize: 14, marginTop: 4 }}>
                Retail performance overview · Adriatica
              </p>
            </div>

            {/* KPIs */}
            <div style={{ display: 'flex', gap: 16, marginBottom: 24, flexWrap: 'wrap' }}>
              <KpiCard label="Total Revenue" value={kpis ? fmt(kpis.total_revenue) : '—'} color="var(--accent)" />
              <KpiCard label="Total Orders" value={kpis ? kpis.total_orders.toLocaleString() : '—'} color="var(--accent2)" />
              <KpiCard label="Avg Order Value" value={kpis ? fmt(kpis.avg_order_value) : '—'} color="var(--green)" />
              <KpiCard label="Top Category" value={kpis?.top_category ?? '—'} color="var(--amber)" />
            </div>

            {/* row 1 */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
              <ChartCard title="Monthly Revenue">
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={monthly ?? []} margin={{ top: 0, right: 0, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                    <XAxis dataKey="month" tick={{ fontSize: 11, fill: 'var(--muted)' }} tickLine={false} />
                    <YAxis tick={{ fontSize: 11, fill: 'var(--muted)' }} tickLine={false} tickFormatter={v => `$${(v/1000).toFixed(0)}k`} />
                    <Tooltip content={<CustomTooltip formatter={fmt} />} />
                    <Bar dataKey="revenue" name="Revenue" fill="var(--accent)" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>

              <ChartCard title="Revenue by Category">
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie data={categories ?? []} dataKey="revenue" nameKey="category"
                      cx="50%" cy="50%" innerRadius={55} outerRadius={90}
                      paddingAngle={3}>
                      {(categories ?? []).map((_, i) => (
                        <Cell key={i} fill={COLORS[i % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip content={<CustomTooltip formatter={fmt} />} />
                    <Legend wrapperStyle={{ fontSize: 12, color: 'var(--muted)' }} />
                  </PieChart>
                </ResponsiveContainer>
              </ChartCard>
            </div>

            {/* row 2 */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <ChartCard title="Top 8 Products by Revenue">
                <ResponsiveContainer width="100%" height={260}>
                  <BarChart data={topProducts ?? []} layout="vertical" margin={{ top: 0, right: 0, left: 80, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" horizontal={false} />
                    <XAxis type="number" tick={{ fontSize: 11, fill: 'var(--muted)' }} tickLine={false} tickFormatter={v => `$${(v/1000).toFixed(0)}k`} />
                    <YAxis type="category" dataKey="product" tick={{ fontSize: 10, fill: 'var(--muted)' }} tickLine={false} width={80}
                      tickFormatter={v => v.length > 18 ? v.slice(0, 18) + '…' : v} />
                    <Tooltip content={<CustomTooltip formatter={fmt} />} />
                    <Bar dataKey="revenue" name="Revenue" fill="var(--green)" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>

              <ChartCard title="Monthly Order Count">
                <ResponsiveContainer width="100%" height={260}>
                  <LineChart data={monthlyOrders ?? []} margin={{ top: 0, right: 16, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                    <XAxis dataKey="month" tick={{ fontSize: 11, fill: 'var(--muted)' }} tickLine={false} />
                    <YAxis tick={{ fontSize: 11, fill: 'var(--muted)' }} tickLine={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Line type="monotone" dataKey="orders" name="Orders" stroke="var(--amber)"
                      strokeWidth={2} dot={{ fill: 'var(--amber)', r: 4 }} activeDot={{ r: 6 }} />
                  </LineChart>
                </ResponsiveContainer>
              </ChartCard>
            </div>
          </>
        )}

        {activeTab === 'ai chat' && (
          <div style={{ maxWidth: 720, margin: '0 auto', height: 'calc(100vh - 56px)', display: 'flex', flexDirection: 'column' }}>
            <div style={{ marginBottom: 20 }}>
              <h1 style={{ fontSize: 22, fontWeight: 700, color: 'var(--text)' }}>AI Sales Assistant</h1>
              <p style={{ color: 'var(--muted)', fontSize: 14, marginTop: 4 }}>Powered by Claude + MCP tools</p>
            </div>

            {/* API key */}
            <div style={{ ...card, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 12 }}>
              <span style={{ fontSize: 13, color: 'var(--muted)', whiteSpace: 'nowrap' }}>Anthropic API key</span>
              <input
                type="password"
                placeholder="sk-ant-..."
                value={apiKey}
                onChange={e => setApiKey(e.target.value)}
                style={{
                  flex: 1, background: 'var(--surface2)', border: '1px solid var(--border)',
                  borderRadius: 8, padding: '8px 12px', color: 'var(--text)', fontSize: 13,
                  outline: 'none',
                }}
              />
              {apiKey && <span style={{ color: 'var(--green)', fontSize: 13 }}>✓</span>}
            </div>

            {/* messages */}
            <div style={{ flex: 1, overflowY: 'auto', padding: '4px 0', marginBottom: 12 }}>
              {messages.map((m, i) => <ChatBubble key={i} role={m.role} content={m.content} />)}
              {sending && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--muted)', fontSize: 13, marginBottom: 12 }}>
                  <div style={{ width: 28, height: 28, borderRadius: '50%', background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 13 }}>✦</div>
                  <span style={{ fontStyle: 'italic' }}>Thinking…</span>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* input */}
            <form onSubmit={sendMessage} style={{ display: 'flex', gap: 10 }}>
              <input
                value={input}
                onChange={e => setInput(e.target.value)}
                placeholder={apiKey ? 'Ask about revenue, products, trends…' : 'Enter your API key above first'}
                disabled={!apiKey || sending}
                style={{
                  flex: 1, background: 'var(--surface)', border: '1px solid var(--border)',
                  borderRadius: 10, padding: '12px 16px', color: 'var(--text)', fontSize: 14,
                  outline: 'none', transition: 'border-color 0.15s',
                }}
                onFocus={e => e.target.style.borderColor = 'var(--accent)'}
                onBlur={e => e.target.style.borderColor = 'var(--border)'}
              />
              <button type="submit" disabled={!apiKey || !input.trim() || sending} style={{
                background: 'var(--accent)', border: 'none', borderRadius: 10,
                padding: '12px 20px', color: '#fff', fontWeight: 600, fontSize: 14,
                cursor: apiKey && input.trim() && !sending ? 'pointer' : 'not-allowed',
                opacity: apiKey && input.trim() && !sending ? 1 : 0.5,
                transition: 'opacity 0.15s',
              }}>
                Send
              </button>
            </form>
          </div>
        )}
      </main>
    </div>
  )
}
