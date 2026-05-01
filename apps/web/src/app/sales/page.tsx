"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface Customer {
  id: number;
  code: string;
  name: string;
  contact_email: string;
  is_active: boolean;
}

interface SOLine {
  id: number;
  item_id: number;
  quantity_ordered: number;
  quantity_allocated: number;
  quantity_shipped: number;
  unit_price: number;
  is_backorder: boolean;
}

interface SalesOrder {
  id: number;
  so_number: string;
  customer_id: number;
  warehouse_id: number;
  status: string;
  total_amount: number;
  required_date: string;
  created_at: string;
  lines: SOLine[];
}

const statusColors: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-700",
  confirmed: "bg-blue-100 text-blue-700",
  picking: "bg-orange-100 text-orange-700",
  shipped: "bg-purple-100 text-purple-700",
  delivered: "bg-green-100 text-green-700",
  cancelled: "bg-red-100 text-red-700",
};

export default function SalesPage() {
  const [orders, setOrders] = useState<SalesOrder[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"orders" | "customers">("orders");

  useEffect(() => {
    Promise.all([api.get("/api/sales/orders"), api.get("/api/sales/customers")])
      .then(([ordersRes, custRes]) => {
        setOrders(ordersRes.data);
        setCustomers(custRes.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const customerMap = Object.fromEntries(customers.map((c) => [c.id, c]));

  const totalRevenue = orders.reduce((sum, o) => sum + o.total_amount, 0);

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">Sales Orders</h1>
          <p className="text-gray-500 text-sm mt-1">Customer orders & fulfillment tracking</p>
        </div>

        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <p className="text-sm text-gray-500">Total Orders</p>
            <p className="text-3xl font-bold text-gray-900 mt-1">{orders.length}</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <p className="text-sm text-gray-500">Total Revenue</p>
            <p className="text-3xl font-bold text-green-600 mt-1">${(totalRevenue / 1000).toFixed(0)}K</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-xl p-4">
            <p className="text-sm text-gray-500">Customers</p>
            <p className="text-3xl font-bold text-gray-900 mt-1">{customers.length}</p>
          </div>
        </div>

        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setTab("orders")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "orders" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Orders ({orders.length})
          </button>
          <button
            onClick={() => setTab("customers")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${tab === "customers" ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"}`}
          >
            Customers ({customers.length})
          </button>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
            {tab === "orders" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">SO #</th>
                    <th className="px-5 py-3">Customer</th>
                    <th className="px-5 py-3">Status</th>
                    <th className="px-5 py-3">Lines</th>
                    <th className="px-5 py-3">Total</th>
                    <th className="px-5 py-3">Required Date</th>
                    <th className="px-5 py-3">Created</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {orders.map((so) => (
                    <tr key={so.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600 font-medium">{so.so_number}</td>
                      <td className="px-5 py-3 text-gray-700">{customerMap[so.customer_id]?.name || so.customer_id}</td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs capitalize ${statusColors[so.status] || "bg-gray-100"}`}>{so.status}</span>
                      </td>
                      <td className="px-5 py-3 text-gray-500">{so.lines.length}</td>
                      <td className="px-5 py-3 font-medium">${so.total_amount.toLocaleString()}</td>
                      <td className="px-5 py-3 text-gray-500">
                        {so.required_date ? new Date(so.required_date).toLocaleDateString() : "-"}
                      </td>
                      <td className="px-5 py-3 text-gray-400">{new Date(so.created_at).toLocaleDateString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            {tab === "customers" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">Code</th>
                    <th className="px-5 py-3">Name</th>
                    <th className="px-5 py-3">Email</th>
                    <th className="px-5 py-3">Orders</th>
                    <th className="px-5 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {customers.map((c) => (
                    <tr key={c.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600">{c.code}</td>
                      <td className="px-5 py-3 font-medium text-gray-800">{c.name}</td>
                      <td className="px-5 py-3 text-gray-500">{c.contact_email}</td>
                      <td className="px-5 py-3 text-gray-500">
                        {orders.filter((o) => o.customer_id === c.id).length}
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
