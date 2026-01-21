'use client';

import { useState } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';

interface PredictionData {
    positions: number[];
    deflections: number[];
    stresses: number[];
    max_stress_mpa: number;
    safety_factor: number;
    status: string;
}

export default function MarineTwinDashboard() {
    const [loading, setLoading] = useState(false);
    const [prediction, setPrediction] = useState<PredictionData | null>(null);
    const [error, setError] = useState<string | null>(null);

    const runPrediction = async () => {
        setLoading(true);
        setError(null);

        try {
            // Request prediction along entire hull
            const positions = Array.from({ length: 50 }, (_, i) => i * 2); // 0 to 100m in 2m increments

            const res = await axios.post(`${API_URL}/predict`, {
                positions: positions,
                sensor_data: []
            });

            setPrediction(res.data);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to get prediction');
        } finally {
            setLoading(false);
        }
    };

    const getStatusColor = (status: string) => {
        switch (status) {
            case 'OK': return 'text-emerald-400 bg-emerald-500/20';
            case 'WARNING': return 'text-yellow-400 bg-yellow-500/20';
            case 'CRITICAL': return 'text-red-400 bg-red-500/20';
            default: return 'text-slate-400 bg-slate-500/20';
        }
    };

    const chartData = prediction ? prediction.positions.map((pos, idx) => ({
        position: pos,
        deflection: Math.abs(prediction.deflections[idx] * 1000), // Convert to mm
        stress: Math.abs(prediction.stresses[idx])
    })) : [];

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
            {/* Header */}
            <header className="border-b border-slate-700/50 bg-slate-900/80 backdrop-blur-sm">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-3xl font-bold text-white">Marine-Twin</h1>
                            <p className="text-slate-400 mt-1">Physics-Informed Neural Network for Hull Structural Analysis</p>
                        </div>
                        <div className="px-3 py-1.5 bg-blue-500/10 border border-blue-500/30 rounded-lg">
                            <span className="text-blue-400 text-sm font-medium">PINN Technology</span>
                        </div>
                    </div>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                {/* Control Panel */}
                <div className="mb-8">
                    <button
                        onClick={runPrediction}
                        disabled={loading}
                        className="px-6 py-3 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors duration-200"
                    >
                        {loading ? 'Analyzing Structure...' : 'Run Structural Analysis'}
                    </button>
                </div>

                {/* Error Display */}
                {error && (
                    <div className="mb-8 p-4 bg-red-500/10 border border-red-500/30 rounded-lg">
                        <p className="text-red-400">{error}</p>
                    </div>
                )}

                {/* Results */}
                {prediction && (
                    <div className="space-y-6">
                        {/* Status Cards */}
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                                <h3 className="text-sm font-medium text-slate-400 mb-2">Structural Status</h3>
                                <p className={`text-2xl font-bold px-3 py-1 rounded inline-block ${getStatusColor(prediction.status)}`}>
                                    {prediction.status}
                                </p>
                            </div>

                            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                                <h3 className="text-sm font-medium text-slate-400 mb-2">Max Stress</h3>
                                <p className="text-3xl font-bold text-white">
                                    {prediction.max_stress_mpa.toFixed(1)} <span className="text-xl text-slate-400">MPa</span>
                                </p>
                                <p className="text-xs text-slate-500 mt-1">Allowable: 234 MPa (ABS)</p>
                            </div>

                            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                                <h3 className="text-sm font-medium text-slate-400 mb-2">Safety Factor</h3>
                                <p className={`text-3xl font-bold ${prediction.safety_factor >= 1.5 ? 'text-emerald-400' : 'text-yellow-400'}`}>
                                    {prediction.safety_factor.toFixed(2)}
                                </p>
                                <p className="text-xs text-slate-500 mt-1">Minimum: 1.50</p>
                            </div>
                        </div>

                        {/* Deflection Chart */}
                        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                            <h3 className="text-lg font-semibold text-white mb-4">Hull Deflection Profile</h3>
                            <ResponsiveContainer width="100%" height={300}>
                                <LineChart data={chartData}>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                                    <XAxis dataKey="position" stroke="#94a3b8" label={{ value: 'Position (m)', position: 'insideBottom', offset: -5, fill: '#94a3b8' }} />
                                    <YAxis stroke="#94a3b8" label={{ value: 'Deflection (mm)', angle: -90, position: 'insideLeft', fill: '#94a3b8' }} />
                                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }} />
                                    <Line type="monotone" dataKey="deflection" stroke="#3b82f6" strokeWidth={2} dot={false} />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>

                        {/* Stress Chart */}
                        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                            <h3 className="text-lg font-semibold text-white mb-4">Bending Stress Distribution</h3>
                            <ResponsiveContainer width="100%" height={300}>
                                <LineChart data={chartData}>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                                    <XAxis dataKey="position" stroke="#94a3b8" label={{ value: 'Position (m)', position: 'insideBottom', offset: -5, fill: '#94a3b8' }} />
                                    <YAxis stroke="#94a3b8" label={{ value: 'Stress (MPa)', angle: -90, position: 'insideLeft', fill: '#94a3b8' }} />
                                    <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }} />
                                    <ReferenceLine y={234} stroke="#ef4444" strokeDasharray="3 3" label={{ value: 'Allowable', fill: '#ef4444' }} />
                                    <Line type="monotone" dataKey="stress" stroke="#f59e0b" strokeWidth={2} dot={false} />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>

                        {/* Technical Details */}
                        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                            <h3 className="text-lg font-semibold text-white mb-3">Physics-Informed Analysis</h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                                <div>
                                    <p className="text-slate-400">Governing Equation:</p>
                                    <p className="text-white font-mono mt-1">EI × d⁴w/dx⁴ = q(x)</p>
                                </div>
                                <div>
                                    <p className="text-slate-400">Boundary Conditions:</p>
                                    <p className="text-white font-mono mt-1">w(0) = w(L) = 0 (Simply Supported)</p>
                                </div>
                                <div>
                                    <p className="text-slate-400">Material:</p>
                                    <p className="text-white mt-1">Marine Steel (E = 210 GPa)</p>
                                </div>
                                <div>
                                    <p className="text-slate-400">Loading:</p>
                                    <p className="text-white mt-1">Sinusoidal Wave (Hydrodynamic)</p>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* Info Footer */}
                <div className="mt-12 pt-8 border-t border-slate-700">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-center">
                        <div>
                            <h3 className="text-2xl font-bold text-white mb-2">Physics-First</h3>
                            <p className="text-slate-400 text-sm">PDE constraints embedded in loss function</p>
                        </div>
                        <div>
                            <h3 className="text-2xl font-bold text-white mb-2">Real-Time SHM</h3>
                            <p className="text-slate-400 text-sm">Structural Health Monitoring with sparse sensors</p>
                        </div>
                        <div>
                            <h3 className="text-2xl font-bold text-white mb-2">ABS Compliant</h3>
                            <p className="text-slate-400 text-sm">Safety factors per classification standards</p>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
}
