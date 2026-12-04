import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

const NAV = [
  { to: "/", label: "Dashboard" },
  { to: "/inventory", label: "Inventory" },
  { to: "/products", label: "Products" },
  { to: "/stores", label: "Stores" },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-brand-800 text-white">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-baseline gap-3">
            <span className="text-lg font-bold tracking-tight">SmartFresh Legacy</span>
            <span className="text-xs text-brand-100">v1.0 · Inventory Management (synthetic demo data)</span>
          </div>
          <div className="flex items-center gap-3 text-xs">
            <span>
              {user?.full_name} · <span className="uppercase">{user?.role.replace("_", " ")}</span>
            </span>
            <button
              className="border border-brand-100 px-2 py-1 hover:bg-brand-700"
              onClick={() => {
                logout();
                navigate("/login");
              }}
            >
              Sign out
            </button>
          </div>
        </div>
        <nav className="bg-brand-700">
          <div className="max-w-7xl mx-auto px-4 flex gap-1">
            {NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `px-4 py-2 text-sm ${isActive ? "bg-white text-brand-800 font-semibold" : "text-brand-50 hover:bg-brand-600"}`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </div>
        </nav>
      </header>
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 py-6">
        <Outlet />
      </main>
      <footer className="text-center text-xs text-gray-400 py-3">
        SmartFresh Foods is a fictional enterprise. All data is synthetic and for training only.
      </footer>
    </div>
  );
}