"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import KPICard from "@/components/KPICard";
import api from "@/lib/api";

interface KPIs {
  total_items: number;
  total_warehouses: number;
  stockout_count: number;
  low_stock_count: number;
  total_stock_value: number;
  open_pos: number;
  draft_pos: number;
  pending_sos: number;
  in_transit_shipments: number;
  shipment_exceptions: number;
  otif_rate: number;
  open_recommendations: number;
  critical_recommendations: number;
}

interface RiskItem {
  item_id: number;
  sku: string;
  name: string;
  warehouse_id: number;
  quantity_on_hand: number;
  quantity_available: number;
  reorder_point: number;
  days_of_stock: number;
  risk_level: string;
}

export default function DashboardPage() {
  const [kpis, setKpis] = useState<KPIs | null>(null);
  const [riskItems, setRiskItems] = useState<RiskItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/api/planning/dashboard/kpis"),
      api.get("/api/planning/dashboard/stockout-risk"),
    ])
      .then(([kpiRes, riskRes]) => {
        setKpis(kpiRes.data);
        setRiskItems(riskRes.data.slice(0, 10));
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const riskBadge = (level: string) => {
    const colors: Record<string, string> = {
      critical: "bg-red-100 text-red-700",
      high: "bg-orange-100 text-orange-700",
      medium: "bg-yellow-100 text-yellow-700",
    };
    return (
      <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${colors[level] || "bg-gray-100 text-gray-600"}`}>
        {level}
      </span>
    );
  };

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">Supply chain overview & key metrics</p>
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : kpis ? (
          <>
            {/* KPI Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
              <KPICard title="Total SKUs" value={kpis.total_items} icon="📦" color="blue" />
              <KPICard title="Warehouses" value={kpis.total_warehouses} icon="🏭" color="blue" />
              <KPICard
                title="Stock Value"
                value={`$${(kpis.total_stock_value / 1000).toFixed(0)}K`}
                icon="💰"
                color="green"
              />
              <KPICard title="OTIF Rate" value={`${kpis.otif_rate}%`} icon="🎯" color={kpis.otif_rate >= 90 ? "green" : "yellow"} />
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
              <KPICard
                title="Stockouts"
                value={kpis.stockout_count}
                subtitle="Items at zero stock"
                icon="⚠️"
                color={kpis.stockout_count > 0 ? "red" : "green"}
              />
              <KPICard
                title="Low Stock"
                value={kpis.low_stock_count}
                subtitle="Below reorder point"
                icon="📉"
                color={kpis.low_stock_count > 5 ? "yellow" : "green"}
              />
              <KPICard
                title="Open POs"
                value={kpis.open_pos}
                subtitle={`${kpis.draft_pos} drafts`}
                icon="🛒"
                color="blue"
              />
              <KPICard
                title="Pending SOs"
                value={kpis.pending_sos}
                subtitle="Awaiting fulfillment"
                icon="📋"
                color="purple"
              />
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
              <KPICard
                title="In Transit"
                value={kpis.in_transit_shipments}
                subtitle="Active shipments"
                icon="🚚"
                color="blue"
              />
              <KPICard
                title="Exceptions"
                value={kpis.shipment_exceptions}
                subtitle="Shipment issues"
                icon="🚨"
                color={kpis.shipment_exceptions > 0 ? "red" : "green"}
              />
              <KPICard
                title="AI Recommendations"
                value={kpis.open_recommendations}
                subtitle={`${kpis.critical_recommendations} critical`}
                icon="🧠"
                color={kpis.critical_recommendations > 0 ? "red" : "blue"}
              />
              <KPICard
                title="Critical Alerts"
                value={kpis.critical_recommendations}
                subtitle="Need immediate action"
                icon="🔴"
                color={kpis.critical_recommendations > 0 ? "red" : "green"}
              />
            </div>

            {/* Stockout Risk Table */}
            <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
              <div className="p-5 border-b border-gray-100">
                <h2 className="font-semibold text-gray-900">Stockout Risk Items</h2>
                <p className="text-sm text-gray-500 mt-0.5">Items approaching or below reorder point</p>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                      <th className="px-5 py-3">SKU</th>
                      <th className="px-5 py-3">Item Name</th>
                      <th className="px-5 py-3">On Hand</th>
                      <th className="px-5 py-3">Available</th>
                      <th className="px-5 py-3">Reorder Pt.</th>
                      <th className="px-5 py-3">Days Stock</th>
                      <th className="px-5 py-3">Risk</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {riskItems.length === 0 ? (
                      <tr>
                        <td colSpan={7} className="px-5 py-8 text-center text-gray-400">
                          ✅ No stockout risk items
                        </td>
                      </tr>
                    ) : (
                      riskItems.map((item) => (
                        <tr key={`${item.item_id}-${item.warehouse_id}`} className="hover:bg-gray-50">
                          <td className="px-5 py-3 font-mono text-blue-600">{item.sku}</td>
                          <td className="px-5 py-3 text-gray-700">{item.name}</td>
                          <td className="px-5 py-3">{item.quantity_on_hand.toFixed(1)}</td>
                          <td className="px-5 py-3">{item.quantity_available.toFixed(1)}</td>
                          <td className="px-5 py-3">{item.reorder_point.toFixed(1)}</td>
                          <td className="px-5 py-3">{item.days_of_stock}</td>
                          <td className="px-5 py-3">{riskBadge(item.risk_level)}</td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        ) : null}
      </div>
    </AppLayout>
  );
}
