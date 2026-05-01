"use client";
import { useEffect, useState } from "react";
import AppLayout from "@/components/AppLayout";
import api from "@/lib/api";

interface Item {
  id: number;
  sku: string;
  name: string;
  category: string;
  unit_of_measure: string;
  unit_cost: number;
  reorder_point: number;
  reorder_qty: number;
  safety_stock: number;
  lead_time_days: number;
  is_active: boolean;
}

interface StockOnHand {
  id: number;
  item_id: number;
  warehouse_id: number;
  quantity_on_hand: number;
  quantity_reserved: number;
  quantity_in_transit: number;
}

interface Warehouse {
  id: number;
  code: string;
  name: string;
  location: string;
}

export default function InventoryPage() {
  const [items, setItems] = useState<Item[]>([]);
  const [stock, setStock] = useState<StockOnHand[]>([]);
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"items" | "stock" | "warehouses">("items");
  const [search, setSearch] = useState("");

  useEffect(() => {
    Promise.all([
      api.get("/api/inventory/items"),
      api.get("/api/inventory/stock"),
      api.get("/api/inventory/warehouses"),
    ])
      .then(([itemsRes, stockRes, whRes]) => {
        setItems(itemsRes.data);
        setStock(stockRes.data);
        setWarehouses(whRes.data);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const warehouseMap = Object.fromEntries(warehouses.map((w) => [w.id, w]));
  const itemMap = Object.fromEntries(items.map((i) => [i.id, i]));

  const filteredItems = items.filter(
    (i) =>
      i.sku.toLowerCase().includes(search.toLowerCase()) ||
      i.name.toLowerCase().includes(search.toLowerCase()) ||
      (i.category || "").toLowerCase().includes(search.toLowerCase())
  );

  return (
    <AppLayout>
      <div className="max-w-7xl mx-auto">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Inventory</h1>
            <p className="text-gray-500 text-sm mt-1">Items, stock levels & warehouses</p>
          </div>
          <input
            type="search"
            placeholder="Search SKU, name, category..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="border border-gray-300 rounded-lg px-4 py-2 text-sm w-64 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Tabs */}
        <div className="flex gap-2 mb-6">
          {(["items", "stock", "warehouses"] as const).map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition ${
                tab === t ? "bg-blue-600 text-white" : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"
              }`}
            >
              {t === "items" ? `Items (${items.length})` : t === "stock" ? `Stock Positions (${stock.length})` : `Warehouses (${warehouses.length})`}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
            {tab === "items" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">SKU</th>
                    <th className="px-5 py-3">Name</th>
                    <th className="px-5 py-3">Category</th>
                    <th className="px-5 py-3">UOM</th>
                    <th className="px-5 py-3">Unit Cost</th>
                    <th className="px-5 py-3">Reorder Pt.</th>
                    <th className="px-5 py-3">Safety Stock</th>
                    <th className="px-5 py-3">Lead Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {filteredItems.map((item) => (
                    <tr key={item.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600 font-medium">{item.sku}</td>
                      <td className="px-5 py-3 text-gray-800">{item.name}</td>
                      <td className="px-5 py-3">
                        <span className="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-xs">{item.category}</span>
                      </td>
                      <td className="px-5 py-3 text-gray-500">{item.unit_of_measure}</td>
                      <td className="px-5 py-3">${item.unit_cost.toFixed(2)}</td>
                      <td className="px-5 py-3">{item.reorder_point}</td>
                      <td className="px-5 py-3">{item.safety_stock}</td>
                      <td className="px-5 py-3">{item.lead_time_days}d</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {tab === "stock" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">SKU</th>
                    <th className="px-5 py-3">Item Name</th>
                    <th className="px-5 py-3">Warehouse</th>
                    <th className="px-5 py-3">On Hand</th>
                    <th className="px-5 py-3">Reserved</th>
                    <th className="px-5 py-3">In Transit</th>
                    <th className="px-5 py-3">Available</th>
                    <th className="px-5 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {stock.map((s) => {
                    const item = itemMap[s.item_id];
                    const wh = warehouseMap[s.warehouse_id];
                    const available = s.quantity_on_hand - s.quantity_reserved;
                    const isLow = item && available <= item.reorder_point;
                    const isOut = s.quantity_on_hand <= 0;
                    return (
                      <tr key={s.id} className="hover:bg-gray-50">
                        <td className="px-5 py-3 font-mono text-blue-600">{item?.sku || s.item_id}</td>
                        <td className="px-5 py-3 text-gray-800">{item?.name || "-"}</td>
                        <td className="px-5 py-3 text-gray-500">{wh?.code || s.warehouse_id}</td>
                        <td className="px-5 py-3 font-medium">{s.quantity_on_hand.toFixed(1)}</td>
                        <td className="px-5 py-3 text-gray-500">{s.quantity_reserved.toFixed(1)}</td>
                        <td className="px-5 py-3 text-gray-500">{s.quantity_in_transit.toFixed(1)}</td>
                        <td className="px-5 py-3 font-medium">{available.toFixed(1)}</td>
                        <td className="px-5 py-3">
                          {isOut ? (
                            <span className="px-2 py-0.5 bg-red-100 text-red-700 rounded-full text-xs">Stockout</span>
                          ) : isLow ? (
                            <span className="px-2 py-0.5 bg-yellow-100 text-yellow-700 rounded-full text-xs">Low</span>
                          ) : (
                            <span className="px-2 py-0.5 bg-green-100 text-green-700 rounded-full text-xs">OK</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}

            {tab === "warehouses" && (
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs text-gray-500 uppercase tracking-wide">
                    <th className="px-5 py-3">Code</th>
                    <th className="px-5 py-3">Name</th>
                    <th className="px-5 py-3">Location</th>
                    <th className="px-5 py-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {warehouses.map((wh) => (
                    <tr key={wh.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-mono text-blue-600 font-medium">{wh.code}</td>
                      <td className="px-5 py-3 text-gray-800">{wh.name}</td>
                      <td className="px-5 py-3 text-gray-500">{wh.location}</td>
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
