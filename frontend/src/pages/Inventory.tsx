import { FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { ErrorBanner, Loading, Modal, Pagination, StatusBadge } from "../components/ui";
import {
  Batch, BatchPage, CATEGORIES, CATEGORY_LABELS, Product, STATUSES, STATUS_LABELS, Store, formatTHB,
} from "../types";

const PAGE_SIZE = 20;

interface FormState {
  product_id: string;
  store_id: string;
  quantity: string;
  unit_cost_thb: string;
  manufacture_date: string;
  expiry_date: string;
  received_date: string;
  status: string;
  notes: string;
}

function today(): string {
  return new Date().toISOString().slice(0, 10);
}

const EMPTY_FORM: FormState = {
  product_id: "",
  store_id: "",
  quantity: "",
  unit_cost_thb: "",
  manufacture_date: today(),
  expiry_date: "",
  received_date: today(),
  status: "in_stock",
  notes: "",
};

export default function Inventory() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";
  const [data, setData] = useState<BatchPage | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [stores, setStores] = useState<Store[]>([]);
  const [error, setError] = useState("");
  const [page, setPage] = useState(1);

  const [q, setQ] = useState("");
  const [storeId, setStoreId] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [expiryFrom, setExpiryFrom] = useState("");
  const [expiryTo, setExpiryTo] = useState("");

  const [editing, setEditing] = useState<Batch | null>(null);
  const [creating, setCreating] = useState(false);
  const [form, setForm] = useState<FormState>(EMPTY_FORM);
  const [formError, setFormError] = useState("");

  const load = useCallback(() => {
    const params = new URLSearchParams({ page: String(page), page_size: String(PAGE_SIZE) });
    if (q) params.set("q", q);
    if (storeId) params.set("store_id", storeId);
    if (category) params.set("category", category);
    if (status) params.set("status", status);
    if (expiryFrom) params.set("expiry_from", expiryFrom);
    if (expiryTo) params.set("expiry_to", expiryTo);
    api<BatchPage>(`/api/inventory?${params}`).then(setData).catch((e) => setError(e.message));
  }, [page, q, storeId, category, status, expiryFrom, expiryTo]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    api<Product[]>("/api/products").then(setProducts).catch(() => undefined);
    api<Store[]>("/api/stores").then(setStores).catch(() => undefined);
  }, []);

  useEffect(() => {
    setPage(1);
  }, [q, storeId, category, status, expiryFrom, expiryTo]);

  function canManage(batch: Batch): boolean {
    return isAdmin || user?.store_id === batch.store_id;
  }

  function openCreate() {
    setForm({
      ...EMPTY_FORM,
      store_id: !isAdmin && user?.store_id ? String(user.store_id) : "",
      manufacture_date: today(),
      received_date: today(),
    });
    setFormError("");
    setCreating(true);
  }

  function openEdit(b: Batch) {
    setForm({
      product_id: String(b.product_id),
      store_id: String(b.store_id),
      quantity: String(b.quantity),
      unit_cost_thb: String(b.unit_cost_thb),
      manufacture_date: b.manufacture_date,
      expiry_date: b.expiry_date,
      received_date: b.received_date,
      status: b.status,
      notes: b.notes,
    });
    setFormError("");
    setEditing(b);
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    setFormError("");
    try {
      if (editing) {
        const body = {
          quantity: Number(form.quantity),
          unit_cost_thb: Number(form.unit_cost_thb),
          manufacture_date: form.manufacture_date,
          expiry_date: form.expiry_date,
          received_date: form.received_date,
          status: form.status,
          notes: form.notes,
        };
        await api(`/api/inventory/${editing.id}`, { method: "PUT", body: JSON.stringify(body) });
      } else {
        const body = {
          product_id: Number(form.product_id),
          store_id: Number(form.store_id),
          quantity: Number(form.quantity),
          unit_cost_thb: Number(form.unit_cost_thb),
          manufacture_date: form.manufacture_date,
          expiry_date: form.expiry_date,
          received_date: form.received_date,
          status: form.status,
          notes: form.notes,
        };
        await api("/api/inventory", { method: "POST", body: JSON.stringify(body) });
      }
      setCreating(false);
      setEditing(null);
      load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Save failed");
    }
  }

  async function remove(b: Batch) {
    if (!window.confirm(`Delete batch ${b.batch_code}?`)) return;
    setError("");
    try {
      await api(`/api/inventory/${b.id}`, { method: "DELETE" });
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  }

  const set = (key: keyof FormState) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  function onProductChange(e: { target: { value: string } }) {
    const pid = e.target.value;
    const product = products.find((p) => String(p.id) === pid);
    setForm((f) => ({
      ...f,
      product_id: pid,
      unit_cost_thb: product ? (product.price_thb * 0.7).toFixed(2) : f.unit_cost_thb,
      expiry_date:
        product && f.manufacture_date
          ? new Date(new Date(f.manufacture_date).getTime() + product.shelf_life_days * 86400000)
              .toISOString()
              .slice(0, 10)
          : f.expiry_date,
    }));
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Inventory Batches</h1>
        <button className="btn-primary" onClick={openCreate}>+ New Batch</button>
      </div>

      <div className="card p-3 grid grid-cols-2 md:grid-cols-6 gap-3 items-end">
        <div className="col-span-2">
          <label className="label">Search (batch / product / SKU)</label>
          <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder="e.g. CHK-001" />
        </div>
        <div>
          <label className="label">Store</label>
          <select className="input" value={storeId} onChange={(e) => setStoreId(e.target.value)}>
            <option value="">All stores</option>
            {stores.map((s) => (
              <option key={s.id} value={s.id}>{s.code}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">Category</label>
          <select className="input" value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{CATEGORY_LABELS[c]}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">Status</label>
          <select className="input" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All</option>
            {STATUSES.map((s) => (
              <option key={s} value={s}>{STATUS_LABELS[s]}</option>
            ))}
          </select>
        </div>
        <div className="grid grid-cols-2 gap-2">
          <div>
            <label className="label">Expiry From</label>
            <input className="input" type="date" value={expiryFrom} onChange={(e) => setExpiryFrom(e.target.value)} />
          </div>
          <div>
            <label className="label">Expiry To</label>
            <input className="input" type="date" value={expiryTo} onChange={(e) => setExpiryTo(e.target.value)} />
          </div>
        </div>
      </div>

      <ErrorBanner message={error} />
      {!data ? (
        <Loading />
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="table-head">Batch Code</th>
                <th className="table-head">Product</th>
                <th className="table-head">Category</th>
                <th className="table-head">Store</th>
                <th className="table-head text-right">Qty</th>
                <th className="table-head text-right">Unit Cost (THB)</th>
                <th className="table-head">MFG Date</th>
                <th className="table-head">Expiry Date</th>
                <th className="table-head">Received</th>
                <th className="table-head">Status</th>
                <th className="table-head">Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((b) => (
                <tr key={b.id} className="hover:bg-gray-50">
                  <td className="table-cell font-mono text-xs">{b.batch_code}</td>
                  <td className="table-cell">
                    <div>{b.product.name}</div>
                    <div className="text-xs text-gray-500 font-mono">{b.product.sku}</div>
                  </td>
                  <td className="table-cell">{CATEGORY_LABELS[b.product.category] ?? b.product.category}</td>
                  <td className="table-cell">
                    <div>{b.store.code}</div>
                    <div className="text-xs text-gray-500">{b.store.province}</div>
                  </td>
                  <td className="table-cell text-right">{b.quantity} {b.product.unit}</td>
                  <td className="table-cell text-right">{formatTHB(b.unit_cost_thb)}</td>
                  <td className="table-cell">{b.manufacture_date}</td>
                  <td className="table-cell">{b.expiry_date}</td>
                  <td className="table-cell">{b.received_date}</td>
                  <td className="table-cell"><StatusBadge status={b.status} /></td>
                  <td className="table-cell whitespace-nowrap">
                    {canManage(b) ? (
                      <>
                        <button className="btn mr-2" onClick={() => openEdit(b)}>Edit</button>
                        <button className="btn-danger" onClick={() => remove(b)}>Delete</button>
                      </>
                    ) : (
                      <span className="text-xs text-gray-400">View only</span>
                    )}
                  </td>
                </tr>
              ))}
              {data.items.length === 0 && (
                <tr><td className="table-cell text-gray-500" colSpan={11}>No batches match the filters.</td></tr>
              )}
            </tbody>
          </table>
          <Pagination page={data.page} pageSize={data.page_size} total={data.total} onPage={setPage} />
        </div>
      )}

      {(creating || editing) && (
        <Modal
          title={editing ? `Edit Batch ${editing.batch_code}` : "New Inventory Batch"}
          onClose={() => { setCreating(false); setEditing(null); }}
        >
          <form onSubmit={submit} className="space-y-3">
            <ErrorBanner message={formError} />
            <div>
              <label className="label">Product</label>
              <select className="input" value={form.product_id} onChange={onProductChange} disabled={!!editing} required>
                <option value="">Select a product…</option>
                {products.map((p) => (
                  <option key={p.id} value={p.id}>{p.sku} — {p.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Store</label>
              <select
                className="input"
                value={form.store_id}
                onChange={set("store_id")}
                disabled={!!editing || !isAdmin}
                required
              >
                <option value="">Select a store…</option>
                {stores.map((s) => (
                  <option key={s.id} value={s.id}>{s.code} — {s.name}</option>
                ))}
              </select>
              {!isAdmin && <p className="text-xs text-gray-500 mt-1">Store managers can only record stock for their own store.</p>}
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Quantity</label>
                <input className="input" type="number" min="0" value={form.quantity} onChange={set("quantity")} required />
              </div>
              <div>
                <label className="label">Unit Cost (THB)</label>
                <input className="input" type="number" step="0.01" min="0" value={form.unit_cost_thb} onChange={set("unit_cost_thb")} required />
              </div>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="label">MFG Date</label>
                <input className="input" type="date" value={form.manufacture_date} onChange={set("manufacture_date")} required />
              </div>
              <div>
                <label className="label">Expiry Date</label>
                <input className="input" type="date" value={form.expiry_date} onChange={set("expiry_date")} required />
              </div>
              <div>
                <label className="label">Received Date</label>
                <input className="input" type="date" value={form.received_date} onChange={set("received_date")} required />
              </div>
            </div>
            <div>
              <label className="label">Status</label>
              <select className="input" value={form.status} onChange={set("status")}>
                {STATUSES.map((s) => (
                  <option key={s} value={s}>{STATUS_LABELS[s]}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Notes</label>
              <textarea className="input" rows={2} value={form.notes} onChange={set("notes")} />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" className="btn" onClick={() => { setCreating(false); setEditing(null); }}>Cancel</button>
              <button className="btn-primary">{editing ? "Save Changes" : "Create Batch"}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}