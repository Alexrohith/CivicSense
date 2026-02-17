import { useState, useRef, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import { Camera, Mic, MapPin, Send, Loader2, AlertTriangle } from 'lucide-react';
import { submitComplaint } from '../api/client';
import L from 'leaflet';

// Fix for default Leaflet icon in Vite/React
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

function LocationMarker({ position, setPosition }) {
    const map = useMapEvents({
        click(e) {
            setPosition(e.latlng);
        },
    });

    useEffect(() => {
        if (position) {
            map.flyTo(position, map.getZoom());
        }
    }, [position, map]);

    return position === null ? null : (
        <Marker position={position}></Marker>
    );
}

const Home = () => {
    const [title, setTitle] = useState('');
    const [description, setDescription] = useState('');
    const [position, setPosition] = useState(null);
    const [image, setImage] = useState(null);
    const [voice, setVoice] = useState(null);
    const [isRecording, setIsRecording] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);

    useEffect(() => {
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                (pos) => {
                    setPosition({ lat: pos.coords.latitude, lng: pos.coords.longitude });
                },
                (err) => {
                    console.error("Location error", err);
                    // Default to a central location (e.g. city center) if blocked
                    setPosition({ lat: 28.6139, lng: 77.2090 }); // New Delhi example
                }
            );
        }
    }, []);

    const startRecording = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorderRef.current = new MediaRecorder(stream);
            audioChunksRef.current = [];

            mediaRecorderRef.current.ondataavailable = (event) => {
                audioChunksRef.current.push(event.data);
            };

            mediaRecorderRef.current.onstop = () => {
                const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
                const audioFile = new File([audioBlob], "recording.wav", { type: "audio/wav" });
                setVoice(audioFile);
            };

            mediaRecorderRef.current.start();
            setIsRecording(true);
        } catch (err) {
            setError("Could not access microphone.");
        }
    };

    const stopRecording = () => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
            setIsRecording(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        setSuccess('');

        if (!position) {
            setError("Please select a location on the map.");
            setLoading(false);
            return;
        }

        const formData = new FormData();
        formData.append('title', title);
        formData.append('description', description);
        formData.append('latitude', position.lat);
        formData.append('longitude', position.lng);
        formData.append('user_id', 1); // Mock User ID

        if (image) formData.append('image', image);
        if (voice) formData.append('voice', voice);

        try {
            await submitComplaint(formData);
            setSuccess("Complaint submitted successfully! AI analysis in progress.");
            setTitle('');
            setDescription('');
            setImage(null);
            setVoice(null);
        } catch (err) {
            console.error("Submission Error:", err);
            if (err.response) {
                console.error("Error Response:", err.response.data);
                setError(`Failed: ${err.response.data.detail || "Server Error"}`);
            } else if (err.request) {
                console.error("No Response:", err.request);
                setError("Network Error: No response from server. Is backend running?");
            } else {
                setError(`Error: ${err.message}`);
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-5xl mx-auto py-8 px-4 sm:px-6 lg:px-8">

            {/* Header Section */}
            <div className="mb-8 border-b-2 border-primary pb-2">
                <h1 className="text-2xl font-bold text-gray-800 uppercase tracking-wide">Lodge Public Grievance</h1>
                <p className="text-sm text-gray-500">Please fill the form below to register a new civic complaint. Fields marked with * are mandatory.</p>
            </div>

            {/* Main Card */}
            <div className="bg-white shadow-lg rounded-xl border border-gray-200 overflow-hidden">
                <div className="bg-gray-50 px-8 py-4 border-b border-gray-200 flex items-center justify-between">
                    <h2 className="text-lg font-bold text-gray-800 flex items-center gap-2">
                        <MapPin className="h-5 w-5 text-primary" /> Grievance Registration Form
                    </h2>
                    <span className="text-xs font-mono bg-blue-100 text-blue-800 px-2 py-1 rounded border border-blue-200">
                        VER: 2.1.0
                    </span>
                </div>

                <div className="p-8">
                    {error && (
                        <div className="mb-6 bg-red-50 border-l-4 border-red-800 p-4">
                            <div className="flex">
                                <AlertTriangle className="h-5 w-5 text-red-800 mr-2" />
                                <div className="text-sm text-red-800 font-medium">{error}</div>
                            </div>
                        </div>
                    )}
                    {success && (
                        <div className="mb-6 bg-green-50 border-l-4 border-green-600 p-6 text-center">
                            <h3 className="text-lg font-bold text-green-800 mb-2">Complaint Registered Successfully!</h3>
                            <p className="text-green-700">{success}</p>
                            <p className="text-sm text-gray-500 mt-2">You will receive an SMS acknowledgement shortly.</p>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-6">
                        {/* 1. Basic Details */}
                        <div className="bg-slate-50 p-4 rounded-lg border border-slate-200">
                            <h3 className="text-sm font-bold text-gray-500 uppercase mb-4 tracking-wider border-b border-gray-200 pb-1">Grievance Details</h3>
                            <div className="grid grid-cols-1 gap-6">
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-1">Grievance Subject <span className="text-red-600">*</span></label>
                                    <input
                                        type="text"
                                        required
                                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-800 focus:ring-blue-800 sm:text-sm p-2.5 border"
                                        value={title}
                                        onChange={(e) => setTitle(e.target.value)}
                                        placeholder="e.g., Deep Pothole on Main St causing traffic hazard"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-1">Detailed Description <span className="text-red-600">*</span></label>
                                    <textarea
                                        required
                                        rows={4}
                                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-800 focus:ring-blue-800 sm:text-sm p-2.5 border"
                                        value={description}
                                        onChange={(e) => setDescription(e.target.value)}
                                        placeholder="Please provide specific details about the issue..."
                                    />
                                </div>
                            </div>
                        </div>

                        {/* 2. Evidence Upload */}
                        <div className="bg-slate-50 p-4 rounded-lg border border-slate-200">
                            <h3 className="text-sm font-bold text-gray-500 uppercase mb-4 tracking-wider border-b border-gray-200 pb-1">Supporting Evidence</h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Upload Photo <span className="text-xs font-normal text-gray-500">(Optional)</span></label>
                                    <label className="flex flex-col items-center justify-center w-full h-36 border-2 border-gray-300 border-dashed rounded-lg cursor-pointer bg-white hover:bg-gray-50 transition-colors">
                                        <div className="flex flex-col items-center justify-center pt-5 pb-6">
                                            <Camera className="w-8 h-8 mb-2 text-gray-400" />
                                            <p className="text-sm text-gray-500 text-center px-4">{image ? image.name : "Click to capture/upload photo proof"}</p>
                                        </div>
                                        <input type="file" className="hidden" accept="image/*" onChange={(e) => setImage(e.target.files[0])} />
                                    </label>
                                </div>

                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Voice Complaint <span className="text-xs font-normal text-gray-500">(Optional)</span></label>
                                    <div className="flex flex-col items-center justify-center w-full h-36 border-2 border-gray-300 rounded-lg bg-white">
                                        <div className="flex items-center gap-4">
                                            <button
                                                type="button"
                                                onClick={isRecording ? stopRecording : startRecording}
                                                className={`p-4 rounded-full ${isRecording ? 'bg-red-600 animate-pulse ring-4 ring-red-100' : 'bg-blue-600 hover:bg-blue-700'} text-white shadow-lg transition-all`}
                                            >
                                                <Mic className="w-6 h-6" />
                                            </button>
                                            <div className="flex flex-col">
                                                <span className="text-sm font-bold text-gray-700">
                                                    {isRecording ? "Listening..." : "Tap to Record"}
                                                </span>
                                                <span className="text-xs text-gray-500">
                                                    {voice ? "Audio Capture Saved" : "Speak to describe"}
                                                </span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>

                        {/* 3. Location */}
                        <div className="bg-slate-50 p-4 rounded-lg border border-slate-200">
                            <h3 className="text-sm font-bold text-gray-500 uppercase mb-4 tracking-wider border-b border-gray-200 pb-1">Incident Location</h3>
                            <div className="h-72 w-full rounded-lg overflow-hidden border border-gray-300 shadow-inner">
                                {position ? (
                                    <MapContainer center={position} zoom={13} style={{ height: '100%', width: '100%' }}>
                                        <TileLayer
                                            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                                        />
                                        <LocationMarker position={position} setPosition={setPosition} />
                                    </MapContainer>
                                ) : (
                                    <div className="h-full flex items-center justify-center bg-gray-100">
                                        <Loader2 className="animate-spin text-gray-400" /> <span className="ml-2 text-gray-500">Acquiring GPS Location...</span>
                                    </div>
                                )}
                            </div>
                            <p className="text-xs text-gray-500 mt-2 text-center bg-yellow-50 py-1 border border-yellow-100 rounded">
                                <MapPin className="inline h-3 w-3 mb-0.5" /> Please ensure the marker is accurately placed at the grievance site.
                            </p>
                        </div>

                        {/* Submit Actions */}
                        <div className="pt-4 flex items-center justify-end border-t border-gray-100">
                            <button
                                type="submit"
                                disabled={loading}
                                className="w-full md:w-auto flex justify-center py-3 px-8 border border-transparent rounded shadow-sm text-sm font-bold text-white bg-[#0B3C5D] hover:bg-[#072a42] focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-900 disabled:opacity-50 transition-colors uppercase tracking-wide"
                            >
                                {loading ? <Loader2 className="animate-spin h-5 w-5 mr-2" /> : <Send className="h-5 w-5 mr-2" />}
                                {loading ? 'Submitting to Server...' : 'Submit Grievance'}
                            </button>
                        </div>
                    </form>
                </div>
            </div>

            <div className="mt-8 text-center text-xs text-gray-400">
                <p>&copy; 2026 CivicSense Platforms. All rights reserved.</p>
            </div>
        </div>
    );
};

export default Home;
