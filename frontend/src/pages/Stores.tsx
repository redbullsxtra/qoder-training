import { FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { ErrorBanner, Loading, Modal } from "../components/ui";
import { REGIONS, Store } from "../types";

interface FormState {
  code: string;
  name: string;
  province: string;
  region: string;
  address: string;
  manager_name: string;
  phone: string;
  opened_date: string;
  is_active: boolean;
}

const EMPTY_FORM: FormState = {
  code: "",
  name: "",
  province: "",
  region: REGIONS[0],
  address: "",
  manager_name: "",
  phone: "",
  opened_date: "",
  is_active: true,
};

export default function Stores() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";
  const [items, setItems] = useState<Store[] | null>(null);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");
  const [region, setRegion] = useState("");
  const [editing, setEditing] = useState<Store | null>(null);
  const [creating, setCreating] = useState(false);
  const [form, setForm] = useState<FormState>(EMPTY_FORM);
  const [formError, setFormError] = useState("");

  const load = useCallback(() => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (region) params.set("region", region);
    api<Store[]>(`/api/stores?${params}`).then(setItems).catch((e) => setError(e.message));
  }, [q, region]);

  useEffect(() => {
    load();
  }, [load]);

  function openCreate() {
    setForm(EMPTY_FORM);
    setFormError("");
    setCreating(true);
  }

  function openEdit(s: Store) {
    setForm({
      code: s.code,
      name: s.name,
      province: s.province,
      region: s.region,
      address: s.address,
      manager_name: s.manager_name,
      phone: s.phone,
      opened_date: s.opened_date ?? "",
      is_active: s.is_active,
    });
    setFormError("");
    setEditing(s);
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    setFormError("");
    const body = { ...form, opened_date: form.opened_date || null };
    try {
      if (editing) {
        const { code: _code, ...update } = body;
        await api(`/api/stores/${editing.id}`, { method: "PUT", body: JSON.stringify(update) });
      } else {
        await api("/api/stores", { method: "POST", body: JSON.stringify(body) });
      }
      setCreating(false);
      setEditing(null);
      load();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Save failed");
    }
  }

  async function remove(s: Store) {
    if (!window.confirm(`Delete store ${s.code} — ${s.name}?`)) return;
    setError("");
    try {
      await api(`/api/stores/${s.id}`, { method: "DELETE" });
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
        <h1 className="text-xl font-semibold">Stores</h1>
        {isAdmin && (
          <button className="btn-primary" onClick={openCreate}>
            + New Store
          </button>
        )}
      </div>

      <div className="card p-3 flex flex-wrap gap-3 items-end">
        <div className="w-64">
          <label className="label">Search (name / code / province)</label>
          <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder="e.g. Chiang Mai" />
        </div>
        <div className="w-44">
          <label className="label">Region</label>
          <select className="input" value={region} onChange={(e) => setRegion(e.target.value)}>
            <option value="">All regions</option>
            {REGIONS.map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>
        </div>
        {items && <span className="text-xs text-gray-500 ml-auto">{items.length} store(s)</span>}
      </div>

      <ErrorBanner message={error} />
      {!items ? (
        <Loading />
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="table-head">Code</th>
                <th className="table-head">Name</th>
                <th className="table-head">Province</th>
                <th className="table-head">Region</th>
                <th className="table-head">Manager</th>
                <th className="table-head">Phone</th>
                <th className="table-head">Opened</th>
                <th className="table-head">Active</th>
                {isAdmin && <th className="table-head">Actions</th>}
              </tr>
            </thead>
            <tbody>
              {items.map((s) => (
                <tr key={s.id} className="hover:bg-gray-50">
                  <td className="table-cell font-mono text-xs">{s.code}</td>
                  <td className="table-cell">{s.name}</td>
                  <td className="table-cell">{s.province}</td>
                  <td className="table-cell">{s.region}</td>
                  <td className="table-cell">{s.manager_name}</td>
                  <td className="table-cell">{s.phone}</td>
                  <td className="table-cell">{s.opened_date ?? "—"}</td>
                  <td className="table-cell">{s.is_active ? "Yes" : "No"}</td>
                  {isAdmin && (
                    <td className="table-cell whitespace-nowrap">
                      <button className="btn mr-2" onClick={() => openEdit(s)}>Edit</button>
                      <button className="btn-danger" onClick={() => remove(s)}>Delete</button>
                    </td>
                  )}
                </tr>
              ))}
              {items.length === 0 && (
                <tr><td className="table-cell text-gray-500" colSpan={9}>No stores match the filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {(creating || editing) && (
        <Modal title={editing ? `Edit Store ${editing.code}` : "New Store"} onClose={() => { setCreating(false); setEditing(null); }}>
          <form onSubmit={submit} className="space-y-3">
            <ErrorBanner message={formError} />
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Code</label>
                <input className="input" value={form.code} onChange={set("code")} disabled={!!editing} required />
              </div>
              <div>
                <label className="label">Region</label>
                <select className="input" value={form.region} onChange={set("region")}>
                  {REGIONS.map((r) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
              </div>
            </div>
            <div>
              <label className="label">Name</label>
              <input className="input" value={form.name} onChange={set("name")} required />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Province</label>
                <input className="input" value={form.province} onChange={set("province")} required />
              </div>
              <div>
                <label className="label">Opened Date</label>
                <input className="input" type="date" value={form.opened_date} onChange={set("opened_date")} />
              </div>
            </div>
            <div>
              <label className="label">Address</label>
              <input className="input" value={form.address} onChange={set("address")} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Manager Name</label>
                <input className="input" value={form.manager_name} onChange={set("manager_name")} />
              </div>
              <div>
                <label className="label">Phone</label>
                <input className="input" value={form.phone} onChange={set("phone")} />
              </div>
            </div>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={form.is_active}
                onChange={(e) => setForm((f) => ({ ...f, is_active: e.target.checked }))}
              />
              Active
            </label>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" className="btn" onClick={() => { setCreating(false); setEditing(null); }}>Cancel</button>
              <button className="btn-primary">{editing ? "Save Changes" : "Create Store"}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}