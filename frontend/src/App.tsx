import { useEffect, useMemo, useState } from 'react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

type Category = { id: number; name: string }
type Expense = {
  id: number
  amount: number
  type: 'INCOME' | 'EXPENSE'
  occurred_at: string
  note?: string | null
  category_id?: number | null
}

export function App() {
  const [categories, setCategories] = useState<Category[]>([])
  const [expenses, setExpenses] = useState<Expense[]>([])
  const [name, setName] = useState('')
  const [form, setForm] = useState({ amount: '', type: 'EXPENSE', occurred_at: '', note: '', category_id: '' })
  const [summary, setSummary] = useState<{ income: number; expense: number } | null>(null)

  const fetchCategories = async () => {
    const res = await fetch(`${API_URL}/api/categories`)
    setCategories(await res.json())
  }
  const fetchExpenses = async () => {
    const res = await fetch(`${API_URL}/api/expenses`)
    setExpenses(await res.json())
  }
  const fetchSummary = async () => {
    const res = await fetch(`${API_URL}/api/expenses/summary`)
    setSummary(await res.json())
  }

  useEffect(() => {
    fetchCategories()
    fetchExpenses()
    fetchSummary()
  }, [])

  const handleAddCategory = async () => {
    if (!name.trim()) return
    await fetch(`${API_URL}/api/categories`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name }) })
    setName('')
    fetchCategories()
  }

  const handleAddExpense = async () => {
    const payload = {
      amount: parseFloat(form.amount),
      type: form.type as 'INCOME' | 'EXPENSE',
      occurred_at: new Date(form.occurred_at).toISOString(),
      note: form.note || undefined,
      category_id: form.category_id ? parseInt(form.category_id) : undefined,
    }
    await fetch(`${API_URL}/api/expenses`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
    setForm({ amount: '', type: 'EXPENSE', occurred_at: '', note: '', category_id: '' })
    fetchExpenses()
    fetchSummary()
  }

  const income = summary?.income ?? 0
  const expense = summary?.expense ?? 0
  const balance = useMemo(() => income - expense, [income, expense])

  return (
    <div className="container">
      <h1>Expense Tracker</h1>

      <section className="section">
        <div className="card">
          <div className="row spread">
            <div className="stats">
              <span className="badge income"><span className="muted">Income</span><span className="value">{income.toFixed(2)}</span></span>
              <span className="badge expense"><span className="muted">Expense</span><span className="value">{expense.toFixed(2)}</span></span>
              <span className="badge balance"><span className="muted">Balance</span><span className="value">{balance.toFixed(2)}</span></span>
            </div>
            <button className="btn btn-outline" onClick={fetchSummary}>Refresh</button>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Categories</h2>
          <div className="row" style={{ marginBottom: 8 }}>
            <input className="input" placeholder="New category" value={name} onChange={(e) => setName(e.target.value)} />
            <button className="btn btn-primary" onClick={handleAddCategory}>Add</button>
          </div>
          <ul className="list">
            {categories.map((c) => (
              <li key={c.id} className="chip">{c.name}</li>
            ))}
          </ul>
        </div>
      </section>

      <section className="section">
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Add Expense/Income</h2>
          <div className="grid">
            <input className="input" placeholder="Amount" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
            <select className="select" value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })}>
              <option value="EXPENSE">EXPENSE</option>
              <option value="INCOME">INCOME</option>
            </select>
            <input className="input" type="datetime-local" value={form.occurred_at} onChange={(e) => setForm({ ...form, occurred_at: e.target.value })} />
            <select className="select" value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })}>
              <option value="">No category</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
            <input className="input" placeholder="Note" value={form.note} onChange={(e) => setForm({ ...form, note: e.target.value })} />
          </div>
          <div className="row" style={{ marginTop: 8 }}>
            <button className="btn btn-primary" onClick={handleAddExpense}>Save</button>
            <button className="btn btn-outline" onClick={() => setForm({ amount: '', type: 'EXPENSE', occurred_at: '', note: '', category_id: '' })}>Clear</button>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Recent</h2>
          <table className="table">
            <thead>
              <tr>
                <th>When</th>
                <th style={{ textAlign: 'right' }}>Amount</th>
                <th>Type</th>
                <th>Category</th>
                <th>Note</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((e) => (
                <tr key={e.id}>
                  <td>{new Date(e.occurred_at).toLocaleString()}</td>
                  <td style={{ textAlign: 'right' }}>{e.amount.toFixed(2)}</td>
                  <td>{e.type}</td>
                  <td>{categories.find((c) => c.id === e.category_id)?.name || '-'}</td>
                  <td>{e.note || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}


