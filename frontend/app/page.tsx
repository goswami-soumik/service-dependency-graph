"use client";

import { useState, useEffect } from "react";
// @ts-ignore
import DependencyGraph from "../components/DependencyGraph";
import { Search, Activity, Zap, Clock } from "lucide-react";

export default function Home() {
    const [graphData, setGraphData] = useState({ nodes: [], links: [] });
    const [selectedNode, setSelectedNode] = useState<any>(null);
    const [targetRps, setTargetRps] = useState<number>(1000);
    const [simulationResult, setSimulationResult] = useState<any>(null);
    const [searchDepth, setSearchDepth] = useState<number>(1);
    const [searchResults, setSearchResults] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [selectedWindow, setSelectedWindow] = useState("5m");

    const timeWindows = [
        { label: "Last 5 Minutes", value: "5m" },
        { label: "Last 15 Minutes", value: "15m" },
        { label: "Last 30 Minutes", value: "30m" },
        { label: "Last 1 Hour", value: "1h" },
        { label: "Last 6 Hours", value: "6h" },
        { label: "Last 12 Hours", value: "12h" },
        { label: "Last 24 Hours", value: "24h" },
        { label: "Last 2 Days", value: "2d" },
        { label: "Last 7 Days", value: "7d" },
    ];

    const fetchGraph = async () => {
        try {
            const res = await fetch(`/api/backend/graph?window=${selectedWindow}`);
            const data = await res.json();
            setGraphData(data);
        } catch (e) {
            console.error("Failed to fetch graph", e);
        }
    };

    useEffect(() => {
        fetchGraph();
    }, [selectedWindow]); // Refetch when window changes

    useEffect(() => {
        const interval = setInterval(fetchGraph, 10000); // Polling every 10s
        return () => clearInterval(interval);
    }, [selectedWindow]);

    const handleSimulate = async () => {
        if (!selectedNode) return;
        setLoading(true);
        try {
            const res = await fetch("/api/backend/simulate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    service_id: selectedNode.id,
                    target_rps: Number(targetRps)
                })
            });
            const data = await res.json();
            setSimulationResult(data);
        } catch (e) {
            console.error("Simulation failed", e);
        } finally {
            setLoading(false);
        }
    };

    const handleSearch = async () => {
        if (!selectedNode) return;
        setLoading(true);
        try {
            const res = await fetch(`/api/backend/search?service_id=${selectedNode.id}&depth=${searchDepth}`);
            const data = await res.json();
            setSearchResults(data);
        } catch (e) {
            console.error("Search failed", e);
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="flex h-screen bg-gray-950 text-white overflow-hidden">
            {/* Sidebar */}
            <div className="w-80 bg-gray-900 border-r border-gray-800 p-6 flex flex-col gap-6 overflow-y-auto">
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">
                    Service Graph
                </h1>

                {/* Time Range Selector */}
                <div className="flex items-center gap-2 bg-gray-800 p-2 rounded-lg border border-gray-700">
                    <Clock size={16} className="text-gray-400" />
                    <select
                        value={selectedWindow}
                        onChange={(e) => setSelectedWindow(e.target.value)}
                        className="bg-transparent text-sm text-white focus:outline-none w-full cursor-pointer"
                    >
                        {timeWindows.map(w => (
                            <option key={w.value} value={w.value}>{w.label}</option>
                        ))}
                    </select>
                </div>

                {/* Selected Node Info */}
                <div className="p-4 bg-gray-800 rounded-lg border border-gray-700">
                    <h2 className="text-sm font-semibold text-gray-400 uppercase mb-2">Selected Service</h2>
                    {selectedNode ? (
                        <div>
                            <div className="text-xl font-bold text-white mb-1">{selectedNode.id}</div>
                            <div className="text-sm text-gray-400">ID: {selectedNode.index}</div>
                        </div>
                    ) : (
                        <div className="text-gray-500 italic">Select a node from the graph</div>
                    )}
                </div>

                {/* Simulation Panel */}
                <div className="space-y-4">
                    <div className="flex items-center gap-2 text-yellow-400 font-semibold">
                        <Activity size={20} /> Scaling Simulator
                    </div>
                    <div className="space-y-2">
                        <label className="text-sm text-gray-400">Target RPS</label>
                        <input
                            type="number"
                            className="w-full bg-gray-950 border border-gray-700 rounded px-3 py-2 text-white"
                            value={targetRps}
                            onChange={(e) => setTargetRps(Number(e.target.value))}
                        />
                    </div>
                    <button
                        onClick={handleSimulate}
                        disabled={!selectedNode || loading}
                        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white py-2 rounded-lg font-medium transition-colors flex items-center justify-center gap-2"
                    >
                        <Zap size={16} /> Run Simulation
                    </button>

                    {simulationResult && (
                        <div className="mt-4 p-3 bg-gray-950 rounded border border-gray-800 text-xs font-mono max-h-40 overflow-y-auto">
                            <pre>{JSON.stringify(simulationResult, null, 2)}</pre>
                        </div>
                    )}
                </div>

                <div className="border-t border-gray-800 my-2"></div>

                {/* Search Panel */}
                <div className="space-y-4">
                    <div className="flex items-center gap-2 text-emerald-400 font-semibold">
                        <Search size={20} /> Deep Search
                    </div>
                    <div className="space-y-2">
                        <label className="text-sm text-gray-400">Depth</label>
                        <input
                            type="number"
                            className="w-full bg-gray-950 border border-gray-700 rounded px-3 py-2 text-white"
                            value={searchDepth}
                            onChange={(e) => setSearchDepth(Number(e.target.value))}
                        />
                    </div>
                    <button
                        onClick={handleSearch}
                        disabled={!selectedNode || loading}
                        className="w-full bg-emerald-600 hover:bg-emerald-700 disabled:bg-gray-700 text-white py-2 rounded-lg font-medium transition-colors"
                    >
                        Find Downstream
                    </button>
                    {searchResults && (
                        <div className="mt-4 p-3 bg-gray-950 rounded border border-gray-800 text-sm">
                            <div className="font-semibold text-gray-400 mb-1">Found Services:</div>
                            <div className="flex flex-wrap gap-2">
                                {searchResults.downstream?.map((svc: string) => (
                                    <span key={svc} className="px-2 py-1 bg-gray-800 rounded text-gray-300 text-xs">{svc}</span>
                                ))}
                                {searchResults.downstream?.length === 0 && <span className="text-gray-500">None found</span>}
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {/* Main Content - Graph */}
            <div className="flex-1 relative bg-black">
                <DependencyGraph data={graphData} onNodeClick={setSelectedNode} />

                <div className="absolute top-4 right-4 bg-gray-900/80 backdrop-blur p-3 rounded-lg border border-gray-700 text-xs">
                    <div className="flex items-center gap-2 mb-1">
                        <span className="w-3 h-3 rounded-full bg-blue-500"></span> Edge Service
                    </div>
                    <div className="flex items-center gap-2">
                        <span className="w-3 h-3 rounded-full bg-emerald-500"></span> Downstream Service
                    </div>
                </div>

                {/* Loading Overlay */}
                {loading && (
                    <div className="absolute inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
                        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
                    </div>
                )}
            </div>
        </main>
    );
}
