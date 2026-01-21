'use client';

import { useState } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/cjs/styles/prism';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface Context {
    content: string;
    source: string;
    score: number;
    retrieval_type: string;
}

interface QueryResponse {
    answer: string;
    cypher_query: string | null;
    contexts: Context[];
    confidence: number;
}

const EXAMPLE_QUERIES = [
    "What inspection requirements apply to bulk carriers over 15 years old?",
    "Which structural components require ultrasonic testing?",
    "What are the requirements for Group 3 plating thickness?",
    "How often should side shell plating be inspected on aging vessels?"
];

export default function Home() {
    const [query, setQuery] = useState('');
    const [loading, setLoading] = useState(false);
    const [response, setResponse] = useState<QueryResponse | null>(null);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!query.trim()) return;

        setLoading(true);
        setError(null);
        setResponse(null);

        try {
            const res = await axios.post(`${API_URL}/query`, {
                question: query,
                auto_translate: true
            });
            setResponse(res.data);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to process query');
        } finally {
            setLoading(false);
        }
    };

    const loadExample = (exampleQuery: string) => {
        setQuery(exampleQuery);
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
            {/* Header */}
            <header className="border-b border-slate-700/50 bg-slate-900/80 backdrop-blur-sm">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-3xl font-bold text-white">NaviGraph-RAG</h1>
                            <p className="text-slate-400 mt-1">Maritime Regulatory Compliance Intelligence</p>
                        </div>
                        <div className="flex items-center gap-3">
                            <div className="px-3 py-1.5 bg-emerald-500/10 border border-emerald-500/30 rounded-lg">
                                <span className="text-emerald-400 text-sm font-medium">ABS Rules Knowledge Graph</span>
                            </div>
                        </div>
                    </div>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                {/* Query Input */}
                <div className="mb-8">
                    <form onSubmit={handleSubmit} className="space-y-4">
                        <div>
                            <label htmlFor="query" className="block text-sm font-medium text-slate-300 mb-2">
                                Ask about ABS Rules and Inspection Requirements
                            </label>
                            <textarea
                                id="query"
                                rows={3}
                                className="w-full px-4 py-3 bg-slate-800/50 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                                placeholder="e.g., What inspection requirements apply to bulk carriers over 15 years old?"
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={loading || !query.trim()}
                            className="px-6 py-3 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors duration-200"
                        >
                            {loading ? 'Processing...' : 'Search Knowledge Graph'}
                        </button>
                    </form>

                    {/* Example Queries */}
                    <div className="mt-6">
                        <p className="text-sm text-slate-400 mb-3">Try these examples:</p>
                        <div className="flex flex-wrap gap-2">
                            {EXAMPLE_QUERIES.map((example, idx) => (
                                <button
                                    key={idx}
                                    onClick={() => loadExample(example)}
                                    className="px-3 py-1.5 bg-slate-800/50 hover:bg-slate-700/50 border border-slate-700 text-slate-300 text-sm rounded-lg transition-colors duration-200"
                                >
                                    {example.slice(0, 50)}...
                                </button>
                            ))}
                        </div>
                    </div>
                </div>

                {/* Error Display */}
                {error && (
                    <div className="mb-8 p-4 bg-red-500/10 border border-red-500/30 rounded-lg">
                        <p className="text-red-400">{error}</p>
                    </div>
                )}

                {/* Response Display */}
                {response && (
                    <div className="space-y-6">
                        {/* Answer */}
                        <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-xl font-semibold text-white">Answer</h2>
                                <div className="flex items-center gap-2">
                                    <span className="text-sm text-slate-400">Confidence:</span>
                                    <span className={`px-2 py-1 rounded text-sm font-medium ${response.confidence > 0.7 ? 'bg-emerald-500/20 text-emerald-400' :
                                            response.confidence > 0.4 ? 'bg-yellow-500/20 text-yellow-400' :
                                                'bg-red-500/20 text-red-400'
                                        }`}>
                                        {(response.confidence * 100).toFixed(0)}%
                                    </span>
                                </div>
                            </div>
                            <div className="prose prose-invert max-w-none">
                                <ReactMarkdown>{response.answer}</ReactMarkdown>
                            </div>
                        </div>

                        {/* Cypher Query */}
                        {response.cypher_query && (
                            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                                <h3 className="text-lg font-semibold text-white mb-3">Generated Cypher Query</h3>
                                <SyntaxHighlighter language="cypher" style={vscDarkPlus} customStyle={{
                                    background: '#0f172a',
                                    padding: '1rem',
                                    borderRadius: '0.5rem'
                                }}>
                                    {response.cypher_query}
                                </SyntaxHighlighter>
                            </div>
                        )}

                        {/* Retrieved Contexts */}
                        {response.contexts.length > 0 && (
                            <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6">
                                <h3 className="text-lg font-semibold text-white mb-4">Retrieved Contexts ({response.contexts.length})</h3>
                                <div className="space-y-4">
                                    {response.contexts.map((ctx, idx) => (
                                        <div key={idx} className="bg-slate-900/50 border border-slate-700 rounded-lg p-4">
                                            <div className="flex items-center justify-between mb-2">
                                                <span className="text-sm font-medium text-slate-300">{ctx.source}</span>
                                                <div className="flex items-center gap-2">
                                                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${ctx.retrieval_type === 'graph' ? 'bg-blue-500/20 text-blue-400' : 'bg-purple-500/20 text-purple-400'
                                                        }`}>
                                                        {ctx.retrieval_type}
                                                    </span>
                                                    <span className="text-xs text-slate-500">Score: {ctx.score.toFixed(2)}</span>
                                                </div>
                                            </div>
                                            <p className="text-slate-400 text-sm">{ctx.content.slice(0, 200)}...</p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                )}

                {/* Footer Info */}
                <div className="mt-12 pt-8 border-t border-slate-700">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-center">
                        <div>
                            <h3 className="text-2xl font-bold text-white mb-2">Graph RAG</h3>
                            <p className="text-slate-400 text-sm">Neo4j Knowledge Graph + Vector Search</p>
                        </div>
                        <div>
                            <h3 className="text-2xl font-bold text-white mb-2">Multi-Hop Reasoning</h3>
                            <p className="text-slate-400 text-sm">Complex regulatory dependency traversal</p>
                        </div>
                        <div>
                            <h3 className="text-2xl font-bold text-white mb-2">ABS Standards</h3>
                            <p className="text-slate-400 text-sm">160+ years of maritime safety expertise</p>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
}
