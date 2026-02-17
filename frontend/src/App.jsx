import { useState } from 'react';
import Home from './pages/Home';
import Dashboard from './pages/Dashboard';
import './App.css';

function App() {
    const [activeTab, setActiveTab] = useState('dashboard'); // 'grievance' or 'dashboard'

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Logo and Title */}
            <div className="bg-white border-b">
                <div className="container mx-auto px-4 py-4 flex justify-between items-center">
                    <div className="flex items-center gap-3">
                        <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center text-white font-bold">
                            CS
                        </div>
                        <div>
                            <h1 className="text-2xl font-bold text-gray-800">CIVICSENSE</h1>
                            <p className="text-sm text-gray-600">AI-Powered Multi-Input Predictive Civic Intelligence Platform</p>
                        </div>
                    </div>
                    <div className="text-right">
                        <div className="text-sm text-gray-600">Login As</div>
                        <div className="text-blue-600 font-semibold">↓ Operational</div>
                    </div>
                </div>
            </div>

            {/* Navigation Tabs */}
            <nav className="bg-gray-800 text-white">
                <div className="container mx-auto px-4">
                    <div className="flex gap-1">
                        <button
                            onClick={() => setActiveTab('grievance')}
                            className={`px-6 py-3 font-medium transition-colors ${activeTab === 'grievance'
                                ? 'bg-blue-600 text-white'
                                : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                                }`}
                        >
                            Lodge Grievance
                        </button>
                        <button
                            onClick={() => setActiveTab('dashboard')}
                            className={`px-6 py-3 font-medium transition-colors ${activeTab === 'dashboard'
                                ? 'bg-blue-600 text-white'
                                : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                                }`}
                        >
                            Nodal Officer Dashboard
                        </button>
                    </div>
                </div>
            </nav>

            {/* Content Area */}
            <main className="container mx-auto">
                {activeTab === 'grievance' ? <Home /> : <Dashboard />}
            </main>

            {/* Footer */}
            <footer className="bg-gray-100 border-t mt-8 py-4 text-center text-sm text-gray-600">
                © 2025 CivicSense Platform. All rights reserved.
            </footer>
        </div>
    );
}

export default App;
