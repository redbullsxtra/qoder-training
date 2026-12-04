import { FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { ErrorBanner, Loading, Modal } from "../components/ui";
import { CATEGORIES, CATEGORY_LABELS, Product, formatTHB } from "../types";

const STORAGE_TYPES = ["chilled", "frozen", "ambient"];

interface FormState {
  sku: string;
  name: string;
  category: string;
  unit: string;
  price_thb: string;
  shelf_life_days: string;
  storage_type: string;
  description: string;
  is_active: boolean;
}

const EMPTY_FORM: FormState = {
  sku: "",
  name: "",
  category: CATEGORIES[0],
  unit: "kg",
  price_thb: "",
  shelf_life_days: "",
  storage_type: "chilled",
  description: "",
  is_active: true,
};

export default function Products() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";
  const [items, setItems] = useState<Product[] | null>(null);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [editing, setEditing] = useState<Product | null>(null);
  const [creating, setCreating] = useState(false);
  const [form, setForm] = useState<FormState>(EMPTY_FORM);
  const [formError, setFormError] = useState("");

  const load = useCallback(() => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (category) params.set("category", category);
    api<Product[]>(`/api/products?${params}`).then(setItems).catch((e) => setError(e.message));
  }, [q, category]);

  useEffect(() => {
    load();
  }, [load]);

  function openCreate() {
    setForm(EMPTY_FORM);
    setFormError("");
    setCreating(true);
  }

  function openEdit(p: Product) {
    setForm({
      sku: p.sku,
      name: p.name,
      category: p.category,
      unit: p.unit,
      price_thb: String(p.price_thb),
      shelf_life_days: String(p.shelf_life_days),
      storage_type: p.storage_type,
      description: p.description,
      is_active: p.is_active,
    });
    setFormError("");
    setEditing(p);
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    setFormError("");
    const body = {
      ...form,
      price_thb: Number(form.price_thb),
      shelf_life_days: Number(form.shelf_life_days),
    };
    try {
      if (editing) {
        const { sku: _sku, ...update } = body;
        await api(`/api/products/${editing.id}`, { method: "PUT", body: JSON.stringify(update) });
      } else {
        await api("/api/products", { method: "POST", body: JSON.stringify(body) });
      }
      setCreating(false);
      setEditing(null);
      load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Save failed");
    }
  }

  async function remove(p: Product) {
    if (!window.confirm(`Delete product ${p.sku} — ${p.name}?`)) return;
    setError("");
    try {
      await api(`/api/products/${p.id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  }

  const set = (key: keyof FormState) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Products</h1>
        {isAdmin && (
          <button className="btn-primary" onClick={openCreate}>
            + New Product
          </button>
        )}
      </div>

      <div className="card p-3 flex flex-wrap gap-3 items-end">
        <div className="w-64">
          <label className="label">Search (name / SKU)</label>
          <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder="e.g. chicken" />
        </div>
        <div className="w-48">
          <label className="label">Category</label>
          <select className="input" value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All categories</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{CATEGORY_LABELS[c]}</option>
            ))}
          </select>
        </div>
        {items && <span className="text-xs text-gray-500 ml-auto">{items.length} product(s)</span>}
      </div>

      <ErrorBanner message={error} />
      {!items ? (
        <Loading />
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="table-head">SKU</th>
                <th className="table-head">Name</th>
                <th className="table-head">Category</th>
                <th className="table-head">Storage</th>
                <th className="table-head text-right">Price (THB)</th>
                <th className="table-head">Unit</th>
                <th className="table-head text-right">Shelf Life (days)</th>
                <th className="table-head">Active</th>
                {isAdmin && <th className="table-head">Actions</th>}
              </tr>
            </thead>
            <tbody>
              {items.map((p) => (
                <tr key={p.id} className="hover:bg-gray-50">
                  <td className="table-cell font-mono text-xs">{p.sku}</td>
                  <td className="table-cell">{p.name}</td>
                  <td className="table-cell">{CATEGORY_LABELS[p.category] ?? p.category}</td>
                  <td className="table-cell capitalize">{p.storage_type}</td>
                  <td className="table-cell text-right">{formatTHB(p.price_thb)}</td>
                  <td className="table-cell">{p.unit}</td>
                  <td className="table-cell text-right">{p.shelf_life_days}</td>
                  <td className="table-cell">{p.is_active ? "Yes" : "No"}</td>
                  {isAdmin && (
                    <td className="table-cell whitespace-nowrap">
                      <button className="btn mr-2" onClick={() => openEdit(p)}>Edit</button>
                      <button className="btn-danger" onClick={() => remove(p)}>Delete</button>
                    </td>
                  )}
                </tr>
              ))}
              {items.length === 0 && (
                <tr><td className="table-cell text-gray-500" colSpan={9}>No products match the filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {(creating || editing) && (
        <Modal title={editing ? `Edit Product ${editing.sku}` : "New Product"} onClose={() => { setCreating(false); setEditing(null); }}>
          <form onSubmit={submit} className="space-y-3">
            <ErrorBanner message={formError} />
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">SKU</label>
                <input className="input" value={form.sku} onChange={set("sku")} disabled={!!editing} required />
              </div>
              <div>
                <label className="label">Category</label>
                <select className="input" value={form.category} onChange={set("category")}>
                  {CATEGORIES.map((c) => (
                    <option key={c} value={c}>{CATEGORY_LABELS[c]}</option>
                  ))}
                </select>
              </div>
            </div>
            <div>
              <label className="label">Name</label>
              <input className="input" value={form.name} onChange={set("name")} required />
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="label">Price (THB)</label>
                <input className="input" type="number" step="0.01" min="0.01" value={form.price_thb} onChange={set("price_thb")} required />
              </div>
              <div>
                <label className="label">Unit</label>
                <input className="input" value={form.unit} onChange={set("unit")} required />
              </div>
              <div>
                <label className="label">Shelf Life (days)</label>
                <input className="input" type="number" min="1" value={form.shelf_life_days} onChange={set("shelf_life_days")} required />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Storage Type</label>
                <select className="input" value={form.storage_type} onChange={set("storage_type")}>
                  {STORAGE_TYPES.map((s) => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
              </div>
              <div className="flex items-end pb-2">
                <label className="flex items-center gap-2 text-sm">
                  <input
                    type="checkbox"
                    checked={form.is_active}
                    onChange={(e) => setForm((f) => ({ ...f, is_active: e.target.checked }))}
                  />
                  Active
                </label>
              </div>
            </div>
            <div>
              <label className="label">Description</label>
              <textarea className="input" rows={2} value={form.description} onChange={set("description")} />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" className="btn" onClick={() => { setCreating(false); setEditing(null); }}>Cancel</button>
              <button className="btn-primary">{editing ? "Save Changes" : "Create Product"}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}