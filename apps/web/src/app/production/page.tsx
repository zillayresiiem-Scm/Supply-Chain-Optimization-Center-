"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface WorkOrder {
  id: number;
  wo_number: string;
  bom_id: number;
  warehouse_id: number;
  quantity_to_produce: number;
  quantity_produced: number;
  status: string;
  planned_start: string;
  planned_end: string;
  created_at: string;
}

interface BOM {
  id: number;
  finished_item_id: number;
  version: string;
  is_active: boolean;
  lines: { id: number; component_item_id: number; quantity_per: number; unit_of_measure: string }[];
}

const statusColors: Record<string, string> = {
  planned: "bg-gray-100 text-gray-700",
  in_progress: "bg-blue-100 text-blue-700",
  completed: "bg-green-100 text-green-700",
  cancelled: "bg-red-100 text-red-700",
};

export default function ProductionPage() {
  const [workOrders, setWorkOrders] = useState<WorkOrder[]>([]);
  const [boms, setBoms] = useState<BOM[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"workorders" | "boms">("workorders");

  useEffect(() => {
    Promise.all([api.get("/api/production/work-orders"), api.get("/api/production/boms")])
      .then(([woRes, bomRes]) => {
        setWorkOrders(woRes.data);
        setBoms(bomRes.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const statusCounts = workOrders.reduce((acc, wo) => {
    acc[wo.status] = (acc[wo.status] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">Production</h1>
          <p className="text-gray-500 text-sm mt-1">Work orders & bills of material</p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
          {Object.entries(statusCounts).map(([status, count]) => (
            <div key={status} className="bg-white border border-gray-200 rounded-xl p-4">
              <p className="text-sm text-gray-500 capitalize">{status.replace("_", " ")}</p>
              <p className="text-3xl font-bold text-gray-900">{count}</p>
            </div>
          ))}
        </div>

        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setTab("workorders")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "workorders" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Work Orders ({workOrders.length})
          </button>
          <button
            onClick={() => setTab("boms")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "boms" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Bills of Material ({boms.length})
          </button>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
            {tab === "workorders" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">WO #</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3">Qty to Produce</th>
                    <th className="px-5 py-3">Qty Produced</th>
                    <th className="px-5 py-3">Progress</th>
                    <th className="px-5 py-3">Planned Start</th>
                    <th className="px-5 py-3">Planned End</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {workOrders.map((wo) => {
                    const pct = wo.quantity_to_produce > 0 ? Math.round((wo.quantity_produced / wo.quantity_to_produce) * 100) : 0;
                    return (
                      <tr key={wo.id} className="hover:bg-gray-50">
                        <td className="px-5 py-3 font-mono text-blue-600 font-medium">{wo.wo_number}</td>
                        <td className="px-5 py-3">
                          <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${statusColors[wo.status] || ""}`}>
                            {wo.status.replace("_", " ")}
                          </span>
                        </td>
                        <td className="px-5 py-3">{wo.quantity_to_produce}</td>
                        <td className="px-5 py-3">{wo.quantity_produced}</td>
                        <td className="px-5 py-3">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 h-2 bg-gray-200 rounded-full">
                              <div
                                className="h-2 bg-blue-500 rounded-full"
                                style={{ width: `${pct}%` }}
                              />
                            </div>
                            <span className="text-xs text-gray-500">{pct}%</span>
                          </div>
                        </td>
                        <td className="px-5 py-3 text-gray-400 text-xs">
                          {wo.planned_start ? new Date(wo.planned_start).toLocaleDateString() : "-"}
                        </td>
                        <td className="px-5 py-3 text-gray-400 text-xs">
                          {wo.planned_end ? new Date(wo.planned_end).toLocaleDateString() : "-"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}

            {tab === "boms" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">BOM ID</th>
                    <th className="px-5 py-3">Finished Item</th>
                    <th className="px-5 py-3">Version</th>
                    <th className="px-5 py-3">Components</th>
                    <th className="px-5 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {boms.map((bom) => (
                    <tr key={bom.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600">{bom.id}</td>
                      <td className="px-5 py-3 text-gray-700">Item #{bom.finished_item_id}</td>
                      <td className="px-5 py-3 text-gray-500">{bom.version}</td>
                      <td className="px-5 py-3 text-gray-500">{bom.lines.length} lines</td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs ${bom.is_active ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"}`}>
                          {bom.is_active ? "Active" : "Inactive"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>
    </AppLayout>
  );
}
