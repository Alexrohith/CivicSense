import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { BarChart as BarChart3, FileText, CheckCircle, AlertTriangle, Clock, Map as MapIcon, Loader2, Activity } from 'lucide-react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet.heat'; // Import leaflet heat
import { getAnalyticsSummary, getComplaintTrends, getMapData, getRecentActivity } from '../api/client';

// Fix for default Leaflet icon
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

// Heatmap Layer Component

const HeatmapLayer = ({ points }) => {
    const map = useMap();

    useEffect(() => {
        if (!points || points.length === 0) return;

        const heat = L.heatLayer(points, {
            radius: 25,
            blur: 15,
            maxZoom: 17,
        }).addTo(map);

        return () => {
            map.removeLayer(heat);
        };
    }, [points, map]);

    return null;
};

const StatCard = ({ title, value, icon: Icon, color }) => {
    const colorClasses = {
        blue: 'bg-blue-100 text-blue-600',
        green: 'bg-green-100 text-green-600',
        yellow: 'bg-yellow-100 text-yellow-600',
        red: 'bg-red-100 text-red-600',
    };

    return (
        <div className="bg-white rounded-lg shadow p-5 flex items-center border border-gray-100 hover:shadow-md transition-shadow">
            <div className={`p-3 rounded-full mr-4 ${colorClasses[color]}`}>
                <Icon className="h-6 w-6" />
            </div>
            <div>
                <p className="text-sm font-medium text-gray-500 uppercase tracking-wide">{title}</p>
                <p className="text-2xl font-bold text-gray-800">{value}</p>
            </div>
        </div>
    );
};

const Dashboard = () => {
    const [summary, setSummary] = useState(null);
    const [trends, setTrends] = useState([]);
    const [mapData, setMapData] = useState({ complaints: [], hotspots: [] });
    const [recentActivity, setRecentActivity] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedComplaint, setSelectedComplaint] = useState(null);
    const [showModal, setShowModal] = useState(false);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [summaryRes, trendsRes, mapRes, recentRes] = await Promise.all([
                    getAnalyticsSummary(),
                    getComplaintTrends(7),
                    getMapData(),
                    getRecentActivity()
                ]);

                setSummary(summaryRes.data);
                setTrends(trendsRes.data.daily_trend || []);
                setMapData(mapRes.data);
                setRecentActivity(recentRes.data);
            } catch (error) {
                console.error("Failed to fetch dashboard data:", error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, []);

    const handleComplaintClick = (complaint) => {
        setSelectedComplaint(complaint);
        setShowModal(true);
    };

    const handleResolve = async () => {
        if (!selectedComplaint) return;

        console.log('🔵 Attempting to resolve complaint:', selectedComplaint.id);

        try {
            const url = `http://localhost:8000/api/v1/complaints/${selectedComplaint.id}/resolve`;
            console.log('🔵 Sending PATCH request to:', url);

            const response = await fetch(url, {
                method: 'PATCH',
                headers: { 'Content-Type': 'application/json' }
            });

            console.log('🔵 Response status:', response.status);
            console.log('🔵 Response ok:', response.ok);

            if (response.ok) {
                const data = await response.json();
                console.log('✅ Success! Response data:', data);

                // Refresh data
                console.log('🔵 Refreshing dashboard data...');
                const recentRes = await getRecentActivity();
                setRecentActivity(recentRes.data);

                const summaryRes = await getAnalyticsSummary();
                setSummary(summaryRes.data);

                console.log('✅ Dashboard refreshed, closing modal');
                setShowModal(false);
                setSelectedComplaint(null);

                alert('Complaint marked as resolved!');
            } else {
                const errorText = await response.text();
                console.error('❌ Server error:', response.status, errorText);
                alert(`Failed to resolve complaint: ${response.status} - ${errorText}`);
            }
        } catch (error) {
            console.error('❌ Network error:', error);
            alert(`Network error: ${error.message}`);
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-screen">
                <Loader2 className="h-12 w-12 animate-spin text-primary" />
            </div>
        );
    }

    return (
        <div className="max-w-7xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
            {/* Header Section */}
            <div className="mb-8 border-b-2 border-primary pb-2 flex justify-between items-end">
                <div>
                    <h1 className="text-2xl font-bold text-gray-800 uppercase tracking-wide">Nodal Officer Dashboard</h1>
                    <p className="text-sm text-gray-500">Real-time monitoring and analysis of public grievances.</p>
                </div>
                <div className="text-right hidden sm:block">
                    <p className="text-xs font-bold text-gray-500 uppercase">Last Updated</p>
                    <p className="text-sm text-blue-800 font-mono">{new Date().toLocaleString()}</p>
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <StatCard title="Total Grievances" value={summary?.total_complaints || 0} icon={FileText} color="blue" />
                <StatCard title="Pending Resolution" value={summary?.pending || 0} icon={Clock} color="yellow" />
                <StatCard title="High Priority" value={summary?.high_urgency || 0} icon={AlertTriangle} color="red" />
                <StatCard title="Resolved Cases" value={summary?.resolved || 0} icon={CheckCircle} color="green" />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">

                {/* AI Priority List (Replaces Chart) */}
                <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-200 lg:col-span-2">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-xl font-bold text-gray-800 flex items-center gap-2">
                            <Activity className="h-6 w-6 text-red-600" />
                            <span>AI Prioritized Issue Grid</span>
                        </h3>
                        <span className="bg-blue-100 text-blue-800 text-xs font-semibold px-2.5 py-0.5 rounded">
                            Sorted by AI Severity Score
                        </span>
                    </div>

                    <div className="overflow-x-auto">
                        <table className="min-w-full bg-white">
                            <thead>
                                <tr className="bg-gray-100 text-gray-600 uppercase text-xs leading-normal">
                                    <th className="py-3 px-6 text-left">Grievance</th>
                                    <th className="py-3 px-6 text-center">Date</th>
                                    <th className="py-3 px-6 text-center">Status</th>
                                    <th className="py-3 px-6 text-center">AI Severity</th>
                                    <th className="py-3 px-6 text-left">AI Analysis</th>
                                </tr>
                            </thead>
                            <tbody className="text-gray-600 text-sm font-light">
                                {recentActivity.length > 0 ? (
                                    recentActivity.map((activity) => (
                                        <tr
                                            key={activity.id}
                                            className="border-b border-gray-200 hover:bg-blue-50 cursor-pointer transition-colors"
                                            onClick={() => handleComplaintClick(activity)}
                                        >
                                            <td className="py-3 px-6 text-left whitespace-nowrap">
                                                <div className="flex items-center">
                                                    <div className={`mr-2 p-1 rounded-full ${activity.category === 'Roads' ? 'bg-gray-200' : 'bg-blue-100'}`}>
                                                        {activity.category === 'Roads' ? <MapIcon size={16} /> : <FileText size={16} />}
                                                    </div>
                                                    <span className="font-medium">{activity.title}</span>
                                                </div>
                                            </td>
                                            <td className="py-3 px-6 text-center">
                                                {new Date(activity.created_at).toLocaleDateString()}
                                            </td>
                                            <td className="py-3 px-6 text-center">
                                                <span className={`py-1 px-3 rounded-full text-xs font-bold 
                                                    ${activity.status === 'OPEN' ? 'bg-orange-100 text-orange-600' :
                                                        activity.status === 'RESOLVED' ? 'bg-green-100 text-green-600' : 'bg-gray-100'}`}>
                                                    {activity.status}
                                                </span>
                                            </td>
                                            <td className="py-3 px-6 text-center">
                                                <div className="flex items-center justify-center">
                                                    <span className={`font-bold text-md ${activity.urgency > 80 ? 'text-red-600' : activity.urgency > 50 ? 'text-orange-500' : 'text-green-600'}`}>
                                                        {Math.round(activity.urgency)}/100
                                                    </span>
                                                </div>
                                                {activity.urgency > 90 && <span className="text-[10px] text-red-500 font-bold block">CRITICAL</span>}
                                            </td>
                                            <td className="py-3 px-6 text-left">
                                                {activity.ai_analysis ? (
                                                    <span className="text-xs italic text-gray-500">{activity.ai_analysis}</span>
                                                ) : (
                                                    <span className="text-xs text-gray-400">Analysis pending...</span>
                                                )}
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td colSpan="5" className="py-4 text-center text-gray-500">No grievances found.</td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>

            </div>

            {/* Map Section */}
            <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-200">
                <h3 className="text-lg font-bold text-gray-800 mb-4 flex items-center gap-2">
                    <MapIcon className="h-5 w-5 text-primary" /> Geospatial Analysis
                </h3>
                <div className="h-96 w-full rounded-lg overflow-hidden border border-gray-300">
                    <MapContainer center={[11.1271, 78.6569]} zoom={7} style={{ height: '100%', width: '100%' }}>
                        <TileLayer
                            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                        />

                        {/* Heatmap Layer */}
                        {mapData.complaints.length > 0 && (
                            <HeatmapLayer points={mapData.complaints.map(c => [c.lat, c.lng, c.urgency_score ? c.urgency_score / 20 : 1])} />
                        )}

                        {/* Complaints Markers */}
                        {mapData.complaints.map(c => (
                            <Marker
                                key={c.id}
                                position={[c.lat, c.lng]}
                            // We could use custom icons based on urgency
                            >
                                <Popup>
                                    <strong>{c.category}</strong><br />
                                    Urgency: {c.urgency_score}
                                </Popup>
                            </Marker>
                        ))}
                    </MapContainer>
                </div>
                <div className="mt-2 flex items-center gap-2 text-xs text-gray-500">
                    <div className="w-3 h-3 rounded-full bg-red-500 opacity-60"></div> High Density
                    <div className="w-3 h-3 rounded-full bg-blue-500 opacity-60 ml-2"></div> Low Density
                </div>
            </div>

            {/* Complaint Detail Modal */}
            {showModal && selectedComplaint && (
                <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-[9999] p-4">
                    <div className="bg-white rounded-xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto relative">
                        <div className="p-6">
                            <div className="flex justify-between items-start mb-6">
                                <h2 className="text-2xl font-bold text-gray-800">Complaint Details</h2>
                                <button
                                    onClick={() => setShowModal(false)}
                                    className="text-gray-400 hover:text-gray-600 transition-colors"
                                >
                                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                                    </svg>
                                </button>
                            </div>

                            <div className="space-y-6">
                                {/* ID and Date */}
                                <div className="grid grid-cols-2 gap-6">
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Complaint ID</p>
                                        <p className="text-xl font-mono text-gray-800">#{selectedComplaint.id}</p>
                                    </div>
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Date Registered</p>
                                        <p className="text-sm text-gray-800">{new Date(selectedComplaint.created_at).toLocaleString()}</p>
                                    </div>
                                </div>

                                {/* Title */}
                                <div>
                                    <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Title</p>
                                    <p className="text-xl font-semibold text-gray-800">{selectedComplaint.title}</p>
                                </div>

                                {/* Description */}
                                {selectedComplaint.description && (
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Description</p>
                                        <p className="text-gray-700 leading-relaxed">{selectedComplaint.description}</p>
                                    </div>
                                )}

                                {/* Category and Status */}
                                <div className="grid grid-cols-2 gap-6">
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Category</p>
                                        <p className="text-lg text-gray-800">{selectedComplaint.category}</p>
                                    </div>
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Status</p>
                                        <span className={`inline-block py-1 px-3 rounded-full text-sm font-bold 
                                            ${selectedComplaint.status === 'open' ? 'bg-orange-100 text-orange-600' :
                                                selectedComplaint.status === 'resolved' ? 'bg-green-100 text-green-600' : 'bg-gray-100'}`}>
                                            {selectedComplaint.status.toUpperCase()}
                                        </span>
                                    </div>
                                </div>

                                {/* AI Severity and Department */}
                                <div className="grid grid-cols-2 gap-6">
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">AI Severity Score</p>
                                        <p className={`text-3xl font-bold ${selectedComplaint.urgency > 80 ? 'text-red-600' :
                                            selectedComplaint.urgency > 50 ? 'text-orange-500' : 'text-green-600'}`}>
                                            {Math.round(selectedComplaint.urgency)}/100
                                        </p>
                                    </div>
                                    <div>
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Assigned Department</p>
                                        <p className="text-lg text-gray-800">{selectedComplaint.category} Department</p>
                                    </div>
                                </div>

                                {/* AI Analysis */}
                                {selectedComplaint.ai_analysis && (
                                    <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
                                        <p className="text-xs font-semibold text-blue-700 uppercase mb-2">AI Analysis</p>
                                        <p className="text-gray-700 italic leading-relaxed">{selectedComplaint.ai_analysis}</p>
                                    </div>
                                )}

                                {/* Location Map */}
                                {selectedComplaint.latitude && selectedComplaint.longitude ? (
                                    <div className="border-t pt-6">
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-3">Location on Map</p>
                                        <div className="h-80 w-full rounded-lg overflow-hidden border-2 border-gray-300 shadow-sm">
                                            <MapContainer
                                                center={[selectedComplaint.latitude, selectedComplaint.longitude]}
                                                zoom={15}
                                                scrollWheelZoom={false}
                                                className="h-full w-full"
                                                style={{ height: '100%', width: '100%' }}
                                            >
                                                <TileLayer
                                                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                                                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                                />
                                                <Marker position={[selectedComplaint.latitude, selectedComplaint.longitude]}>
                                                    <Popup>
                                                        <strong>{selectedComplaint.title}</strong><br />
                                                        {selectedComplaint.category}
                                                    </Popup>
                                                </Marker>
                                            </MapContainer>
                                        </div>
                                        <p className="text-xs text-gray-500 mt-2">
                                            Coordinates: {selectedComplaint.latitude.toFixed(4)}, {selectedComplaint.longitude.toFixed(4)}
                                        </p>
                                    </div>
                                ) : (
                                    <div className="border-t pt-6">
                                        <p className="text-xs font-semibold text-gray-500 uppercase mb-3">Location</p>
                                        <div className="h-32 bg-gray-50 flex items-center justify-center rounded-lg border-2 border-dashed border-gray-300">
                                            <p className="text-gray-500 italic">No location coordinates available for this complaint</p>
                                        </div>
                                    </div>
                                )}
                            </div>

                            {/* Action Buttons */}
                            <div className="mt-8 flex gap-3 border-t pt-6">
                                {selectedComplaint.status !== 'resolved' && (
                                    <button
                                        onClick={handleResolve}
                                        className="flex-1 bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-6 rounded-lg transition-colors flex items-center justify-center gap-2 shadow-md"
                                    >
                                        <CheckCircle className="h-5 w-5" />
                                        Mark as Resolved
                                    </button>
                                )}
                                <button
                                    onClick={() => setShowModal(false)}
                                    className="flex-1 bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-3 px-6 rounded-lg transition-colors"
                                >
                                    Close
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            <div className="mt-8 text-center text-xs text-gray-400">
                <p>&copy; 2026 CivicSense Platforms. All rights reserved.</p>
            </div>
        </div>
    );
};

export default Dashboard;
