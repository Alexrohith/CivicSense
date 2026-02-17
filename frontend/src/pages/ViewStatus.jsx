import { useState } from 'react';
import { Shield, Home, Search, HelpCircle, Phone, Menu, User } from 'lucide-react';
import { Link } from 'react-router-dom';

const ViewStatus = () => {
    // Keeping state variables as requested (simulated "existing" state)
    const [regNum, setRegNum] = useState('');
    const [mobile, setMobile] = useState('');
    const [captcha, setCaptcha] = useState('');
    const [loading, setLoading] = useState(false);

    // Simulated existing submit handler
    const handleSubmit = (e) => {
        e.preventDefault();
        setLoading(true);
        // Simulate API call
        setTimeout(() => {
            alert(`Checking status for: ${regNum}`);
            setLoading(false);
        }, 1500);
    };

    return (
        <div className="min-h-screen bg-gray-50 flex flex-col font-sans py-8">
            {/* 4️⃣ Main Content */}
            <main className="flex-grow flex items-center justify-center px-4 sm:px-6 lg:px-8">
                <div className="max-w-4xl w-full">

                    {/* Centered White Card */}
                    <div className="bg-white rounded-xl shadow-lg border border-gray-100 overflow-hidden">
                        <div className="bg-gray-50 px-6 py-4 border-b border-gray-200">
                            <h2 className="text-lg font-bold text-gray-800 flex items-center gap-2">
                                <Search className="w-5 h-5 text-blue-700" />
                                Track Grievance Status
                            </h2>
                        </div>

                        <div className="p-8">
                            <div className="mb-6">
                                <p className="text-sm text-red-600 font-medium">
                                    Fields marked with * are mandatory.
                                </p>
                            </div>

                            <form onSubmit={handleSubmit} className="space-y-6">
                                {/* Registration Number */}
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
                                    <label className="block text-sm font-bold text-gray-700 md:text-right">
                                        Registration Number <span className="text-red-500">*</span>
                                    </label>
                                    <div className="md:col-span-2">
                                        <input
                                            type="text"
                                            value={regNum}
                                            onChange={(e) => setRegNum(e.target.value)}
                                            className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm p-2.5 border"
                                            placeholder="Enter Grievance Registration No."
                                            required
                                        />
                                    </div>
                                </div>

                                {/* Email or Mobile */}
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
                                    <label className="block text-sm font-bold text-gray-700 md:text-right">
                                        Email id or Mobile number <span className="text-red-500">#</span>
                                    </label>
                                    <div className="md:col-span-2">
                                        <input
                                            type="text"
                                            value={mobile}
                                            onChange={(e) => setMobile(e.target.value)}
                                            className="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm p-2.5 border"
                                            placeholder="Enter Email or Mobile"
                                        />
                                    </div>
                                </div>

                                {/* 5️⃣ Captcha Section */}
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
                                    <label className="block text-sm font-bold text-gray-700 md:text-right">
                                        Security Code <span className="text-red-500">*</span>
                                    </label>
                                    <div className="md:col-span-2 flex items-center gap-4">
                                        <input
                                            type="text"
                                            value={captcha}
                                            onChange={(e) => setCaptcha(e.target.value)}
                                            className="block w-full max-w-[150px] rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm p-2.5 border"
                                            placeholder="Enter Code"
                                            required
                                        />
                                        <div className="h-10 px-4 bg-gray-100 border border-gray-300 rounded flex items-center justify-center font-mono font-bold text-gray-600 tracking-widest select-none bg-opacity-50">
                                            8X92B
                                        </div>
                                        <button type="button" className="text-blue-600 hover:text-blue-800" title="Refresh Code">
                                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                                            </svg>
                                        </button>
                                    </div>
                                </div>

                                {/* 6️⃣ Submit Button */}
                                <div className="flex justify-center md:justify-end mt-8 pt-4 border-t border-gray-100">
                                    <button
                                        type="submit"
                                        disabled={loading}
                                        className="bg-[#0B3C5D] hover:bg-[#072a42] text-white font-bold py-2.5 px-8 rounded shadow transition-colors w-full md:w-auto"
                                    >
                                        {loading ? 'Searching...' : 'Submit'}
                                    </button>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
};

export default ViewStatus;
