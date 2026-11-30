export default function ResultPanel({ result, loading }) {
  if (loading) {
    return (
      <div className="h-full flex items-center justify-center bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="h-full flex items-center justify-center bg-white p-6 rounded-xl border border-gray-200 shadow-sm text-gray-400">
        Run a scan to see the results here.
      </div>
    );
  }

  const isFraud = result.verdict === "Fraud";
  const isSuspicious = result.verdict === "Suspicious";
  
  let color = "bg-green-100 text-green-800 border-green-200";
  if (isFraud) color = "bg-red-100 text-red-800 border-red-200";
  if (isSuspicious) color = "bg-yellow-100 text-yellow-800 border-yellow-200";

  return (
    <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm h-full space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-900">Scan Verdict</h3>
        <span className={`px-4 py-1.5 rounded-full font-bold text-sm border ${color}`}>
          {result.verdict}
        </span>
      </div>
      
      <div>
        <div className="flex justify-between text-sm mb-1">
          <span className="text-gray-500">Confidence Score</span>
          <span className="font-semibold">{Math.round(result.confidence * 100)}%</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2.5">
          <div className="bg-blue-600 h-2.5 rounded-full" style={{ width: `${result.confidence * 100}%` }}></div>
        </div>
      </div>

      <div>
        <h4 className="text-sm font-semibold text-gray-700 mb-2">Why this verdict?</h4>
        <ul className="space-y-2 text-sm text-gray-600">
          {result.reasons.map((reason, idx) => (
            <li key={idx} className="flex gap-2">
              <span className="text-blue-500">•</span> {reason}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
