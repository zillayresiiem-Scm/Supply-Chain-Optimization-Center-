"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface Recommendation {
  id: number;
  recommendation_type: string;
  item_id: number;
  warehouse_id: number;
  vendor_id: number;
  quantity: number;
  urgency: string;
  status: string;
  details: Record<string, unknown>;
  created_at: string;
}

interface Forecast {
  id: number;
  item_id: number;
  method: string;
  horizon_days: number;
  mae: number;
  rmse: number;
  mape: number;
  created_at: string;
}

const urgencyColors: Record<string, string> = {
  critical: "bg-red-100 text-red-700",
  high: "bg-orange-100 text-orange-700",
  normal: "bg-blue-100 text-blue-700",
  low: "bg-gray-100 text-gray-600",
};

const typeLabels: Record<string, string> = {
  po_draft: "📦 Create PO",
  transfer: "🔄 Transfer Stock",
  supplier_late: "⚠️ Supplier Late",
  safety_stock_update: "📊 Update Safety Stock",
};

export default function PlanningPage() {
  const [recs, setRecs] = useState<Recommendation[]>([]);
  const [forecasts, setForecasts] = useState<Forecast[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"recs" | "forecasts">("recs");
  const [running, setRunning] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    Promise.all([api.get("/api/planning/recommendations"), api.get("/api/planning/forecasts")])
      .then(([recRes, fcRes]) => {
        setRecs(recRes.data);
        setForecasts(fcRes.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleAccept = async (id: number) => {
    await api.put(`/api/planning/recommendations/${id}/status?status=accepted`);
    setRecs((prev) => prev.map((r) => (r.id === id ? { ...r, status: "accepted" } : r)));
  };

  const handleDismiss = async (id: number) => {
    await api.put(`/api/planning/recommendations/${id}/status?status=dismissed`);
    setRecs((prev) => prev.map((r) => (r.id === id ? { ...r, status: "dismissed" } : r)));
  };

  const runForecast = async () => {
    setRunning(true);
    setMessage("");
    try {
      const res = await api.post("/api/planning/run-forecast?horizon_days=30");
      setMessage(res.data.message);
      const fcRes = await api.get("/api/planning/forecasts");
      setForecasts(fcRes.data);
    } catch {
      setMessage("Forecast failed. Check API connection.");
    } finally {
      setRunning(false);
    }
  };

  const urgencySummary = recs.reduce((acc, r) => {
    acc[r.urgency] = (acc[r.urgency] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6 flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Planning & AI</h1>
            <p className="text-gray-500 text-sm mt-1">Demand forecasting & replenishment recommendations</p>
          </div>
          <button
            onClick={runForecast}
            disabled={running}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition"
          >
            {running ? "⏳ Running..." : "🧠 Run Forecast"}
          </button>
        </div>

        {message && (
          <div className="mb-4 p-3 bg-green-50 border border-green-200 text-green-700 rounded-lg text-sm">
            ✅ {message}
          </div>
        )}

        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
          {["critical", "high", "normal", "low"].map((u) => (
            <div key={u} className="bg-white border border-gray-200 rounded-xl p-4">
              <p className="text-sm text-gray-500 capitalize">{u}</p>
              <p className="text-3xl font-bold text-gray-900">{urgencySummary[u] || 0}</p>
            </div>
          ))}
        </div>

        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setTab("recs")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "recs" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Recommendations ({recs.length})
          </button>
          <button
            onClick={() => setTab("forecasts")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "forecasts" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Forecasts ({forecasts.length})
          </button>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
            {tab === "recs" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">Type</th>
                    <th className="px-5 py-3">Item</th>
                    <th className="px-5 py-3">Urgency</th>
                    <th className="px-5 py-3">Qty</th>
                    <th className="px-5 py-3">Details</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {recs.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="px-5 py-8 text-center text-gray-400">
                        No recommendations found
                      </td>
                    </tr>
                  ) : (
                    recs.map((r) => (
                      <tr key={r.id} className="hover:bg-gray-50">
                        <td className="px-5 py-3 font-medium text-gray-700">
                          {typeLabels[r.recommendation_type] || r.recommendation_type}
                        </td>
                        <td className="px-5 py-3 text-gray-500">Item #{r.item_id}</td>
                        <td className="px-5 py-3">
                          <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${urgencyColors[r.urgency] || ""}`}>
                            {r.urgency}
                          </span>
                        </td>
                        <td className="px-5 py-3">{r.quantity ?? "-"}</td>
                        <td className="px-5 py-3 text-xs text-gray-400">
                          {r.details ? JSON.stringify(r.details).slice(0, 60) + "…" : "-"}
                        </td>
                        <td className="px-5 py-3">
                          <span className={`px-2 py-0.5 rounded-full text-xs ${r.status === "open" ? "bg-yellow-100 text-yellow-700" : r.status === "accepted" ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>
                            {r.status}
                          </span>
                        </td>
                        <td className="px-5 py-3">
                          {r.status === "open" && (
                            <div className="flex gap-2">
                              <button onClick={() => handleAccept(r.id)} className="text-xs text-green-600 hover:underline">Accept</button>
                              <button onClick={() => handleDismiss(r.id)} className="text-xs text-gray-400 hover:underline">Dismiss</button>
                            </div>
                          )}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            )}

            {tab === "forecasts" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">Item</th>
                    <th className="px-5 py-3">Method</th>
                    <th className="px-5 py-3">Horizon</th>
                    <th className="px-5 py-3">MAE</th>
                    <th className="px-5 py-3">RMSE</th>
                    <th className="px-5 py-3">MAPE (%)</th>
                    <th className="px-5 py-3">Generated</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {forecasts.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="px-5 py-8 text-center text-gray-400">
                        No forecasts yet — click "Run Forecast" above
                      </td>
                    </tr>
                  ) : (
                    forecasts.map((f) => (
                      <tr key={f.id} className="hover:bg-gray-50">
                        <td className="px-5 py-3 text-gray-700">Item #{f.item_id}</td>
                        <td className="px-5 py-3 font-mono text-blue-600">{f.method}</td>
                        <td className="px-5 py-3">{f.horizon_days}d</td>
                        <td className="px-5 py-3">{f.mae?.toFixed(2) ?? "-"}</td>
                        <td className="px-5 py-3">{f.rmse?.toFixed(2) ?? "-"}</td>
                        <td className="px-5 py-3">{f.mape?.toFixed(1) ?? "-"}</td>
                        <td className="px-5 py-3 text-gray-400 text-xs">{new Date(f.created_at).toLocaleDateString()}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>
    </AppLayout>
  );
}
