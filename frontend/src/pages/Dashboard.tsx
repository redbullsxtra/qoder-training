import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { ErrorBanner, Loading, StatusBadge } from "../components/ui";
import { CATEGORY_LABELS, DashboardSummary, formatTHB } from "../types";

export default function Dashboard() {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<DashboardSummary>("/api/dashboard/summary").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <ErrorBanner message={error} />;
  if (!data) return <Loading />;

  const stats = [
    { label: "Products", value: data.total_products.toLocaleString() },
    { label: "Stores", value: data.total_stores.toLocaleString() },
    { label: "Inventory Batches", value: data.total_batches.toLocaleString() },
    { label: "Units In Stock", value: data.total_units.toLocaleString() },
    { label: "Stock Value (THB)", value: formatTHB(data.total_inventory_value_thb) },
  ];

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Inventory Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {stats.map((s) => (
          <div key={s.label} className="card p-4">
            <div className="text-xs text-gray-500 uppercase tracking-wide">{s.label}</div>
            <div className="text-2xl font-bold mt-1">{s.value}</div>
          </div>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="card">
          <div className="px-4 py-2 border-b border-gray-200 font-semibold">Batches by Category</div>
          <table className="w-full">
            <thead>
              <tr>
                <th className="table-head">Category</th>
                <th className="table-head text-right">Batches</th>
                <th className="table-head text-right">Units In Stock</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(CATEGORY_LABELS).map(([key, label]) => (
                <tr key={key}>
                  <td className="table-cell">{label}</td>
                  <td className="table-cell text-right">{data.batches_by_category[key] ?? 0}</td>
                  <td className="table-cell text-right">
                    {(data.units_by_category[key] ?? 0).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <div className="px-4 py-2 border-b border-gray-200 font-semibold">Batches by Store</div>
          <div className="max-h-80 overflow-y-auto">
            <table className="w-full">
              <thead>
                <tr>
                  <th className="table-head">Store</th>
                  <th className="table-head">Province</th>
                  <th className="table-head text-right">Batches</th>
                  <th className="table-head text-right">Units</th>
                </tr>
              </thead>
              <tbody>
                {data.batches_by_store.map((s) => (
                  <tr key={s.store_id}>
                    <td className="table-cell">{s.code}</td>
                    <td className="table-cell">{s.province}</td>
                    <td className="table-cell text-right">{s.batch_count}</td>
                    <td className="table-cell text-right">{s.total_units.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="px-4 py-2 border-b border-gray-200 flex items-center justify-between">
          <span className="font-semibold">Recently Added Batches</span>
          <Link to="/inventory" className="text-brand-700 hover:underline text-xs">
            View all inventory →
          </Link>
        </div>
        <table className="w-full">
          <thead>
            <tr>
              <th className="table-head">Batch</th>
              <th className="table-head">Product</th>
              <th className="table-head">Store</th>
              <th className="table-head text-right">Qty</th>
              <th className="table-head">MFG</th>
              <th className="table-head">Expiry</th>
              <th className="table-head">Status</th>
            </tr>
          </thead>
          <tbody>
            {data.recent_batches.map((b) => (
              <tr key={b.id}>
                <td className="table-cell font-mono text-xs">{b.batch_code}</td>
                <td className="table-cell">{b.product.name}</td>
                <td className="table-cell">{b.store.code}</td>
                <td className="table-cell text-right">{b.quantity}</td>
                <td className="table-cell">{b.manufacture_date}</td>
                <td className="table-cell">{b.expiry_date}</td>
                <td className="table-cell"><StatusBadge status={b.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}