"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface Vendor {
  id: number;
  code: string;
  name: string;
  contact_email: string;
  rating: number;
  is_active: boolean;
}

interface POLine {
  id: number;
  item_id: number;
  quantity_ordered: number;
  quantity_received: number;
  unit_cost: number;
}

interface PO {
  id: number;
  po_number: string;
  vendor_id: number;
  warehouse_id: number;
  status: string;
  total_amount: number;
  expected_delivery: string;
  created_at: string;
  lines: POLine[];
}

const statusColors: Record<string, string> = {
  draft: "bg-gray-100 text-gray-700",
  submitted: "bg-blue-100 text-blue-700",
  approved: "bg-purple-100 text-purple-700",
  received: "bg-green-100 text-green-700",
  cancelled: "bg-red-100 text-red-700",
};

export default function ProcurementPage() {
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [pos, setPos] = useState<PO[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"pos" | "vendors">("pos");

  useEffect(() => {
    Promise.all([api.get("/api/procurement/vendors"), api.get("/api/procurement/purchase-orders")])
      .then(([vRes, poRes]) => {
        setVendors(vRes.data);
        setPos(poRes.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const vendorMap = Object.fromEntries(vendors.map((v) => [v.id, v]));

  const statusSummary = pos.reduce((acc, po) => {
    acc[po.status] = (acc[po.status] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">Procurement</h1>
          <p className="text-gray-500 text-sm mt-1">Purchase orders & vendor management</p>
        </div>

        {/* Summary cards */}
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-6">
          {Object.entries(statusSummary).map(([status, count]) => (
            <div key={status} className="bg-white border border-gray-200 rounded-lg p-3 text-center">
              <p className="text-2xl font-bold text-gray-800">{count}</p>
              <span className={`text-xs px-2 py-0.5 rounded-full ${statusColors[status] || "bg-gray-100 text-gray-600"} capitalize`}>{status}</span>
            </div>
          ))}
        </div>

        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setTab("pos")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "pos" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Purchase Orders ({pos.length})
          </button>
          <button
            onClick={() => setTab("vendors")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "vendors" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Vendors ({vendors.length})
          </button>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
            {tab === "pos" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">PO #</th>
                    <th className="px-5 py-3">Vendor</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3">Lines</th>
                    <th className="px-5 py-3">Total</th>
                    <th className="px-5 py-3">Expected Delivery</th>
                    <th className="px-5 py-3">Created</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {pos.map((po) => (
                    <tr key={po.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600 font-medium">{po.po_number}</td>
                      <td className="px-5 py-3 text-gray-700">{vendorMap[po.vendor_id]?.name || po.vendor_id}</td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${statusColors[po.status] || ""}`}>{po.status}</span>
                      </td>
                      <td className="px-5 py-3 text-gray-500">{po.lines.length}</td>
                      <td className="px-5 py-3 font-medium">${po.total_amount.toLocaleString()}</td>
                      <td className="px-5 py-3 text-gray-500">
                        {po.expected_delivery ? new Date(po.expected_delivery).toLocaleDateString() : "-"}
                      </td>
                      <td className="px-5 py-3 text-gray-400">
                        {new Date(po.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {tab === "vendors" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">Code</th>
                    <th className="px-5 py-3">Name</th>
                    <th className="px-5 py-3">Email</th>
                    <th className="px-5 py-3">Rating</th>
                    <th className="px-5 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {vendors.map((v) => (
                    <tr key={v.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600">{v.code}</td>
                      <td className="px-5 py-3 text-gray-800 font-medium">{v.name}</td>
                      <td className="px-5 py-3 text-gray-500">{v.contact_email}</td>
                      <td className="px-5 py-3">
                        <span className="flex items-center gap-1">
                          {"⭐".repeat(Math.round(v.rating))}
                          <span className="text-gray-400 text-xs">({v.rating.toFixed(1)})</span>
                        </span>
                      </td>
                      <td className="px-5 py-3">
                        <span className="px-2 py-0.5 bg-green-100 text-green-700 rounded-full text-xs">Active</span>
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
