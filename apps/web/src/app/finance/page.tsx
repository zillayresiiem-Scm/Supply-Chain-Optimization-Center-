"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface Invoice {
  id: number;
  invoice_number: string;
  reference_type: string;
  reference_id: number;
  vendor_id: number;
  customer_id: number;
  amount: number;
  status: string;
  due_date: string;
  paid_at: string;
  landed_cost_freight: number;
  landed_cost_duties: number;
  landed_cost_insurance: number;
  created_at: string;
}

const statusColors: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-700",
  approved: "bg-blue-100 text-blue-700",
  paid: "bg-green-100 text-green-700",
  overdue: "bg-red-100 text-red-700",
};

export default function FinancePage() {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    api.get("/api/finance/invoices")
      .then((res) => setInvoices(res.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const filtered = filter === "all" ? invoices : invoices.filter((i) => i.status === filter);

  const totalPending = invoices.filter((i) => i.status === "pending").reduce((s, i) => s + i.amount, 0);
  const totalPaid = invoices.filter((i) => i.status === "paid").reduce((s, i) => s + i.amount, 0);
  const totalOverdue = invoices.filter((i) => i.status === "overdue").reduce((s, i) => s + i.amount, 0);

  const statusCounts = invoices.reduce((acc, i) => {
    acc[i.status] = (acc[i.status] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">Finance</h1>
          <p className="text-gray-500 text-sm mt-1">Invoices, landed costs & payment tracking</p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-white border border-gray-200 rounded-xl p-5">
            <p className="text-sm text-gray-500">Pending</p>
            <p className="text-2xl font-bold text-yellow-600 mt-1">${(totalPending / 1000).toFixed(0)}K</p>
            <p className="text-xs text-gray-400 mt-0.5">{statusCounts.pending || 0} invoices</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-xl p-5">
            <p className="text-sm text-gray-500">Paid</p>
            <p className="text-2xl font-bold text-green-600 mt-1">${(totalPaid / 1000).toFixed(0)}K</p>
            <p className="text-xs text-gray-400 mt-0.5">{statusCounts.paid || 0} invoices</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-xl p-5">
            <p className="text-sm text-gray-500">Overdue</p>
            <p className="text-2xl font-bold text-red-600 mt-1">${(totalOverdue / 1000).toFixed(0)}K</p>
            <p className="text-xs text-gray-400 mt-0.5">{statusCounts.overdue || 0} invoices</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-xl p-5">
            <p className="text-sm text-gray-500">Total Invoices</p>
            <p className="text-2xl font-bold text-gray-800 mt-1">{invoices.length}</p>
            <p className="text-xs text-gray-400 mt-0.5">All time</p>
          </div>
        </div>

        <div className="flex gap-2 mb-6 flex-wrap">
          {["all", "pending", "approved", "paid", "overdue"].map((s) => (
            <button
              key={s}
              onClick={() => setFilter(s)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium capitalize transition ${
                filter === s ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"
              }`}
            >
              {s} {s === "all" ? `(${invoices.length})` : `(${statusCounts[s] || 0})`}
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
                  <th className="px-5 py-3">Invoice #</th>
                  <th className="px-5 py-3">Type</th>
                  <th className="px-5 py-3">Amount</th>
                  <th className="px-5 py-3">Freight</th>
                  <th className="px-5 py-3">Duties</th>
                  <th className="px-5 py-3">Total Landed</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3">Due Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {filtered.map((inv) => {
                  const totalLanded = inv.amount + inv.landed_cost_freight + inv.landed_cost_duties + inv.landed_cost_insurance;
                  return (
                    <tr key={inv.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600 font-medium">{inv.invoice_number}</td>
                      <td className="px-5 py-3">
                        <span className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-xs capitalize">
                          {(inv.reference_type || "").replace("_", " ")}
                        </span>
                      </td>
                      <td className="px-5 py-3 font-medium">${inv.amount.toLocaleString()}</td>
                      <td className="px-5 py-3 text-gray-500">${inv.landed_cost_freight.toFixed(0)}</td>
                      <td className="px-5 py-3 text-gray-500">${inv.landed_cost_duties.toFixed(0)}</td>
                      <td className="px-5 py-3 font-medium text-gray-800">${totalLanded.toLocaleString()}</td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${statusColors[inv.status] || "bg-gray-100"}`}>
                          {inv.status}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-gray-400 text-xs">
                        {inv.due_date ? new Date(inv.due_date).toLocaleDateString() : "-"}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </AppLayout>
  );
}
