"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface Shipment {
  id: number;
  shipment_number: string;
  direction: string;
  carrier: string;
  tracking_number: string;
  origin: string;
  destination: string;
  status: string;
  promised_date: string;
  actual_delivery: string;
  is_on_time: boolean;
  created_at: string;
}

const statusColors: Record<string, string> = {
  pending: "bg-gray-100 text-gray-700",
  in_transit: "bg-blue-100 text-blue-700",
  delivered: "bg-green-100 text-green-700",
  exception: "bg-red-100 text-red-700",
};

export default function LogisticsPage() {
  const [shipments, setShipments] = useState<Shipment[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    api.get("/api/logistics/shipments")
      .then((res) => setShipments(res.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const filtered = filter === "all" ? shipments : shipments.filter((s) => s.status === filter);

  const statusCounts = shipments.reduce((acc, s) => {
    acc[s.status] = (acc[s.status] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const otif = shipments.filter((s) => s.status === "delivered").length > 0
    ? Math.round(
        (shipments.filter((s) => s.status === "delivered" && s.is_on_time).length /
          shipments.filter((s) => s.status === "delivered").length) * 100
      )
    : 0;

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">Logistics</h1>
          <p className="text-gray-500 text-sm mt-1">Shipment tracking & carrier performance</p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-6">
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <p className="text-sm text-gray-500">Total Shipments</p>
            <p className="text-3xl font-bold text-gray-900">{shipments.length}</p>
          </div>
          {Object.entries(statusCounts).map(([status, count]) => (
            <div key={status} className="bg-white border border-gray-200 rounded-xl p-4">
              <p className="text-sm text-gray-500 capitalize">{status.replace("_", " ")}</p>
              <p className="text-3xl font-bold text-gray-900">{count}</p>
            </div>
          ))}
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <p className="text-sm text-gray-500">OTIF</p>
            <p className={`text-3xl font-bold ${otif >= 90 ? "text-green-600" : "text-orange-500"}`}>{otif}%</p>
          </div>
        </div>

        <div className="flex gap-2 mb-6 flex-wrap">
          {["all", "pending", "in_transit", "delivered", "exception"].map((s) => (
            <button
              key={s}
              onClick={() => setFilter(s)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium capitalize transition ${
                filter === s ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"
              }`}
            >
              {s.replace("_", " ")} {s === "all" ? `(${shipments.length})` : `(${statusCounts[s] || 0})`}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                  <th className="px-5 py-3">Shipment #</th>
                  <th className="px-5 py-3">Direction</th>
                  <th className="px-5 py-3">Carrier</th>
                  <th className="px-5 py-3">Tracking</th>
                  <th className="px-5 py-3">Origin → Destination</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3">Promised</th>
                  <th className="px-5 py-3">On Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {filtered.map((s) => (
                  <tr key={s.id} className="hover:bg-gray-50">
                    <td className="px-5 py-3 font-mono text-blue-600 font-medium">{s.shipment_number}</td>
                    <td className="px-5 py-3">
                      <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${s.direction === "inbound" ? "bg-blue-50 text-blue-700" : "bg-purple-50 text-purple-700"}`}>
                        {s.direction === "inbound" ? "⬇ " : "⬆ "}
                        {s.direction}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-gray-600">{s.carrier}</td>
                    <td className="px-5 py-3 font-mono text-xs text-gray-400">{s.tracking_number}</td>
                    <td className="px-5 py-3 text-gray-600 text-xs">{s.origin} → {s.destination}</td>
                    <td className="px-5 py-3">
                      <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${statusColors[s.status] || "bg-gray-100"}`}>
                        {s.status.replace("_", " ")}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-gray-400 text-xs">
                      {s.promised_date ? new Date(s.promised_date).toLocaleDateString() : "-"}
                    </td>
                    <td className="px-5 py-3">
                      {s.status === "delivered" ? (
                        s.is_on_time ? (
                          <span className="text-green-600">✅</span>
                        ) : (
                          <span className="text-red-500">❌</span>
                        )
                      ) : (
                        <span className="text-gray-300">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </AppLayout>
  );
}
