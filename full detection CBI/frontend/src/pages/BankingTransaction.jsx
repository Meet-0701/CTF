import { useState } from 'react';
import axios from 'axios';
import ResultPanel from '../components/ResultPanel';
import { CreditCard } from 'lucide-react';

export default function BankingTransaction() {{
  const [data, setData] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleScan = async () => {{
    if (!data) return;
    setLoading(true);
    try {{
      const res = await axios.post('http://localhost:8000/api/banking-transaction', {{ data }});
      setResult(res.data);
    }} catch (error) {{
      console.error(error);
      setResult({{ verdict: "Error", confidence: 0, reasons: ["Failed to connect to server"] }});
    }}
    setLoading(false);
  }};

  return (
    <div className="space-y-6 h-full flex flex-col">
      <div className="flex items-center gap-3">
        <div className="p-2 bg-blue-100 text-blue-600 rounded-lg">
          <CreditCard size={24} />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Banking Transaction</h1>
          <p className="text-gray-500">Analyze transfers for anomaly markers.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 flex-1">
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm flex flex-col">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Enter data to scan
          </label>
          <textarea 
            value={{data}}
            onChange={{e => setData(e.target.value)}}
            className="w-full flex-1 border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500 p-3"
            placeholder="Paste your content here..."
          />
          <button 
            onClick={{handleScan}}
            disabled={{loading}}
            className="mt-4 w-full bg-blue-600 text-white font-medium py-2.5 rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            {{loading ? "Scanning..." : "Scan Now"}}
          </button>
        </div>

        <div>
          <ResultPanel result={{result}} loading={{loading}} />
        </div>
      </div>
    </div>
  );
}}
