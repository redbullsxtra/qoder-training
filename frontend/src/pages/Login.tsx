import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { ErrorBanner } from "../components/ui";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await login(username, password);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100 px-4">
      <div className="card w-full max-w-sm">
        <div className="bg-brand-800 text-white px-4 py-3">
          <div className="text-lg font-bold">SmartFresh Legacy</div>
          <div className="text-xs text-brand-100">v1.0 · Inventory Management</div>
        </div>
        <form onSubmit={onSubmit} className="p-4 space-y-3">
          <ErrorBanner message={error} />
          <div>
            <label className="label" htmlFor="username">Username</label>
            <input
              id="username"
              className="input"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              required
            />
          </div>
          <div>
            <label className="label" htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              className="input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />
          </div>
          <button className="btn-primary w-full justify-center" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"}
          </button>
          <div className="text-xs text-gray-500 border-t border-gray-200 pt-3 space-y-1">
            <div className="font-semibold">Demo accounts (synthetic):</div>
            <div>admin / admin123 — Administrator</div>
            <div>manager.bkk / manager123 — Store manager (Bangkok Sukhumvit)</div>
            <div>manager.cnx / manager123 — Store manager (Chiang Mai Hang Dong)</div>
          </div>
        </form>
      </div>
    </div>
  );
}