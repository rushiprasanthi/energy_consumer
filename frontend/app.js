const API_URL = "http://localhost:8000/api";

function App() {
    const [readings, setReadings] = React.useState([]);
    const [summary, setSummary] = React.useState(null);
    const [recommendations, setRecommendations] = React.useState([]);
    const [period, setPeriod] = React.useState("day");

    React.useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 30000);
        return () => clearInterval(interval);
    }, [period]);

    const loadData = async () => {
        try {
            const summaryResp = await fetch(`${API_URL}/readings/summary/1?period=${period}`);
            const summaryData = await summaryResp.json();
            setSummary(summaryData);

            const readingsResp = await fetch(`${API_URL}/readings?limit=50`);
            const readingsData = await readingsResp.json();
            setReadings(readingsData.readings);

            const recsResp = await fetch(`${API_URL}/recommendations/1`);
            const recsData = await recsResp.json();
            setRecommendations(recsData.recommendations);
        } catch (error) {
            console.error("Error:", error);
        }
    };

    const simulateReading = async () => {
        const resp = await fetch(`${API_URL}/simulate/reading`);
        const data = await resp.json();
        alert(`Simulated: ${data.power}W from ${data.appliance_name}`);
        loadData();
    };

    const applyRecommendation = async (id) => {
        await fetch(`${API_URL}/recommendations/${id}/apply`, { method: "POST" });
        loadData();
    };

    return (
        <div className="min-h-screen">
            <header className="bg-blue-600 text-white p-6">
                <h1 className="text-3xl font-bold">⚡ Energy Consumption Analyzer</h1>
                <p>Monitor & reduce electricity usage</p>
            </header>

            <main className="max-w-7xl mx-auto p-6">
                {summary && (
                    <div className="grid grid-cols-4 gap-6 mb-8">
                        <div className="bg-blue-50 p-6 rounded-lg">
                            <p className="text-gray-600">Total Energy</p>
                            <p className="text-2xl font-bold">{summary.total_energy_kwh} kWh</p>
                        </div>
                        <div className="bg-green-50 p-6 rounded-lg">
                            <p className="text-gray-600">Avg Power</p>
                            <p className="text-2xl font-bold">{summary.avg_power_watts} W</p>
                        </div>
                        <div className="bg-orange-50 p-6 rounded-lg">
                            <p className="text-gray-600">Max Power</p>
                            <p className="text-2xl font-bold">{summary.max_power_watts} W</p>
                        </div>
                        <div className="bg-purple-50 p-6 rounded-lg">
                            <p className="text-gray-600">Estimated Cost</p>
                            <p className="text-2xl font-bold">₹{summary.estimated_cost_rupees}</p>
                        </div>
                    </div>
                )}

                <div className="bg-white rounded-lg shadow p-6 mb-8">
                    <h3 className="text-lg font-semibold mb-4">🎯 Recommendations</h3>
                    {recommendations.map(rec => (
                        <div key={rec.id} className="p-4 bg-yellow-100 rounded mb-3">
                            <p>{rec.text}</p>
                            <p className="text-sm mt-2">Save: {rec.saving_kwh} kWh (₹{rec.saving_rupees})</p>
                            <button onClick={() => applyRecommendation(rec.id)} 
                                    className="mt-2 bg-blue-500 text-white px-4 py-2 rounded">
                                Apply
                            </button>
                        </div>
                    ))}
                </div>

                <div className="bg-white rounded-lg shadow p-6">
                    <h3 className="text-lg font-semibold mb-4">Recent Readings</h3>
                    <table className="w-full text-sm">
                        <thead className="bg-gray-50">
                            <tr>
                                <th className="p-3">Time</th>
                                <th className="p-3">Appliance</th>
                                <th className="p-3">Room</th>
                                <th className="p-3">Power</th>
                            </tr>
                        </thead>
                        <tbody>
                            {readings.map(r => (
                                <tr key={r.id} className="border-t">
                                    <td className="p-3">{new Date(r.timestamp).toLocaleTimeString()}</td>
                                    <td className="p-3">{r.appliance}</td>
                                    <td className="p-3">{r.room}</td>
                                    <td className="p-3">{r.power} W</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>

                <div className="mt-8">
                    <button onClick={simulateReading} 
                            className="bg-green-500 text-white px-6 py-3 rounded font-semibold">
                        🔄 Simulate Reading
                    </button>
                    <select value={period} onChange={(e) => setPeriod(e.target.value)} 
                            className="ml-4 px-4 py-3 rounded border">
                        <option value="day">24 Hours</option>
                        <option value="week">7 Days</option>
                        <option value="month">30 Days</option>
                    </select>
                </div>
            </main>
        </div>
    );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);