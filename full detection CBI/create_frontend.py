import os

os.makedirs("frontend/src/components", exist_ok=True)
os.makedirs("frontend/src/pages", exist_ok=True)

app_jsx = """import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
// Import all pages here
import UrlFraud from './pages/UrlFraud';
import FakeNews from './pages/FakeNews';
import EmailPhishing from './pages/EmailPhishing';
import PdfScam from './pages/PdfScam';
import ZipScam from './pages/ZipScam';
import PasswordStrength from './pages/PasswordStrength';
import ShoppingSite from './pages/ShoppingSite';
import CreditCard from './pages/CreditCard';
import QrCode from './pages/QrCode';
import LoginPage from './pages/LoginPage';
import BankingTransaction from './pages/BankingTransaction';
import OtpScam from './pages/OtpScam';
import PaymentFraud from './pages/PaymentFraud';
import DocumentFraud from './pages/DocumentFraud';
import JobPortal from './pages/JobPortal';
import LoanApp from './pages/LoanApp';
import SocialMediaScam from './pages/SocialMediaScam';
import AiImage from './pages/AiImage';
import ImageMalware from './pages/ImageMalware';

function App() {
  return (
    <Router>
      <div className="flex h-screen overflow-hidden bg-gray-50">
        <Sidebar />
        <main className="flex-1 overflow-y-auto p-8">
          <div className="max-w-6xl mx-auto">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/url-fraud" element={<UrlFraud />} />
              <Route path="/fake-news" element={<FakeNews />} />
              <Route path="/email-phishing" element={<EmailPhishing />} />
              <Route path="/pdf-scam" element={<PdfScam />} />
              <Route path="/zip-scam" element={<ZipScam />} />
              <Route path="/password-strength" element={<PasswordStrength />} />
              <Route path="/shopping-site" element={<ShoppingSite />} />
              <Route path="/credit-card" element={<CreditCard />} />
              <Route path="/qr-code" element={<QrCode />} />
              <Route path="/login-page" element={<LoginPage />} />
              <Route path="/banking-transaction" element={<BankingTransaction />} />
              <Route path="/otp-scam" element={<OtpScam />} />
              <Route path="/payment-fraud" element={<PaymentFraud />} />
              <Route path="/document-fraud" element={<DocumentFraud />} />
              <Route path="/job-portal" element={<JobPortal />} />
              <Route path="/loan-app" element={<LoanApp />} />
              <Route path="/social-media" element={<SocialMediaScam />} />
              <Route path="/ai-image" element={<AiImage />} />
              <Route path="/image-malware" element={<ImageMalware />} />
            </Routes>
          </div>
        </main>
      </div>
    </Router>
  );
}
export default App;
"""

sidebar_jsx = """import { NavLink } from 'react-router-dom';
import { Home, Link, Mail, CreditCard, FileText, Briefcase, Image as ImageIcon, Lock, FileQuestion } from 'lucide-react';

const sections = [
  { title: "Dashboard", items: [{ name: "Analytics Home", path: "/", icon: Home }] },
  { title: "Link & Web Security", items: [
    { name: "Fraud Link Detection", path: "/url-fraud", icon: Link },
    { name: "Fake Shopping Website", path: "/shopping-site", icon: Link },
    { name: "Fake Login Page", path: "/login-page", icon: Link },
    { name: "Fake QR Code", path: "/qr-code", icon: Link },
  ]},
  { title: "Communication Fraud", items: [
    { name: "Email Phishing", path: "/email-phishing", icon: Mail },
    { name: "OTP Scam", path: "/otp-scam", icon: Mail },
    { name: "Social Media Scam", path: "/social-media", icon: Mail },
  ]},
  { title: "Financial Fraud", items: [
    { name: "Credit Card Fraud", path: "/credit-card", icon: CreditCard },
    { name: "Banking Transaction", path: "/banking-transaction", icon: CreditCard },
    { name: "Online Payment Fraud", path: "/payment-fraud", icon: CreditCard },
  ]},
  { title: "Document & File", items: [
    { name: "PDF Scam", path: "/pdf-scam", icon: FileText },
    { name: "ZIP File Scam", path: "/zip-scam", icon: FileText },
    { name: "Fake Document", path: "/document-fraud", icon: FileText },
  ]},
  { title: "Employment / Loan", items: [
    { name: "Fake Job Portal", path: "/job-portal", icon: Briefcase },
    { name: "Fake Loan App", path: "/loan-app", icon: Briefcase },
  ]},
  { title: "Media Forensics", items: [
    { name: "AI Image Detector", path: "/ai-image", icon: ImageIcon },
    { name: "Malware in Image", path: "/image-malware", icon: ImageIcon },
  ]},
  { title: "Utilities", items: [
    { name: "Password Strength", path: "/password-strength", icon: Lock },
    { name: "Fake News Detection", path: "/fake-news", icon: FileQuestion },
  ]}
];

export default function Sidebar() {
  return (
    <div className="w-64 bg-gray-900 text-gray-300 h-full flex flex-col overflow-y-auto">
      <div className="p-4 bg-gray-950 sticky top-0 z-10">
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <Lock className="text-blue-500" /> Fraud Guard
        </h1>
      </div>
      <div className="p-4 space-y-6">
        {sections.map((section, idx) => (
          <div key={idx}>
            <div className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">
              {section.title}
            </div>
            <ul className="space-y-1">
              {section.items.map((item, i) => (
                <li key={i}>
                  <NavLink
                    to={item.path}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3 py-2 rounded-md transition-colors ${
                        isActive ? "bg-blue-600 text-white" : "hover:bg-gray-800 hover:text-white"
                      }`
                    }
                  >
                    <item.icon size={18} />
                    <span className="text-sm">{item.name}</span>
                  </NavLink>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>
  );
}
"""

result_panel_jsx = """export default function ResultPanel({ result, loading }) {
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
"""

dashboard_jsx = """import { useEffect, useState } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    // In a real app, you'd fetch from your API
    // axios.get('http://localhost:8000/api/analytics').then(res => setStats(res.data));
    setStats({
      total_scans: 124,
      fraud_caught: 42,
      most_flagged_module: "Fraud Link Detection",
      chartData: [
        { name: 'Links', fraud: 15, safe: 30 },
        { name: 'Emails', fraud: 10, safe: 25 },
        { name: 'CC', fraud: 8, safe: 20 },
      ]
    });
  }, []);

  if (!stats) return <div>Loading...</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="text-sm text-gray-500 font-medium">Total Scans</div>
          <div className="text-3xl font-bold mt-2">{stats.total_scans}</div>
        </div>
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="text-sm text-gray-500 font-medium">Fraud Caught</div>
          <div className="text-3xl font-bold text-red-600 mt-2">{stats.fraud_caught}</div>
        </div>
        <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
          <div className="text-sm text-gray-500 font-medium">Top Threat</div>
          <div className="text-xl font-bold mt-2">{stats.most_flagged_module}</div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm h-96">
        <h3 className="font-semibold mb-6">Fraud vs Safe by Category</h3>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={stats.chartData}>
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="fraud" fill="#ef4444" name="Fraud" />
            <Bar dataKey="safe" fill="#22c55e" name="Safe" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
"""

template_page = """import { useState } from 'react';
import axios from 'axios';
import ResultPanel from '../components/ResultPanel';
import { {icon} } from 'lucide-react';

export default function {component_name}() {{
  const [data, setData] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleScan = async () => {{
    if (!data) return;
    setLoading(true);
    try {{
      const res = await axios.post('http://localhost:8000/api/{endpoint}', {{ data }});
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
          <{icon} size={24} />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{title}</h1>
          <p className="text-gray-500">{description}</p>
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
"""

pages_info = [
    ("UrlFraud", "url-fraud", "Fraud Link Detection", "Scan URLs for typosquatting and phishing traits.", "Link"),
    ("FakeNews", "fake-news", "Fake News Detection", "Analyze article text for misinformation patterns.", "FileQuestion"),
    ("EmailPhishing", "email-phishing", "Email Phishing Detection", "Scan raw email body for scam tactics.", "Mail"),
    ("PdfScam", "pdf-scan", "PDF Scam Detection", "Extract text from PDFs to find embedded threats.", "FileText"),
    ("ZipScam", "zip-scan", "ZIP File Scam Detection", "Inspect ZIP files for suspicious extensions.", "FileText"),
    ("PasswordStrength", "password-strength", "Password Strength Checker", "Evaluate entropy and rule-based strength.", "Lock"),
    ("ShoppingSite", "shopping-site", "Fake Shopping Website", "Scan site metadata for scam indicators.", "Link"),
    ("CreditCard", "credit-card", "Credit Card Fraud", "Analyze tabular transaction data.", "CreditCard"),
    ("QrCode", "qr-code", "Fake QR Code", "Decode and scan URLs within QR codes.", "Link"),
    ("LoginPage", "login-page", "Fake Login Page", "Detect spoofed login portals.", "Link"),
    ("BankingTransaction", "banking-transaction", "Banking Transaction", "Analyze transfers for anomaly markers.", "CreditCard"),
    ("OtpScam", "otp-scam", "OTP Scam", "Detect urgency and phishing in SMS/OTP messages.", "Mail"),
    ("PaymentFraud", "payment-fraud", "Online Payment Fraud", "Correlate device fingerprint and payment.", "CreditCard"),
    ("DocumentFraud", "document-fraud", "Fake Document", "Use OCR to find forged document templates.", "FileText"),
    ("JobPortal", "job-portal", "Fake Job Portal", "Scan job descriptions for upfront fee scams.", "Briefcase"),
    ("LoanApp", "loan-app", "Fake Loan App", "Analyze app permissions and terms.", "Briefcase"),
    ("SocialMediaScam", "social-media", "Social Media Scam", "Analyze DM content for crypto/romance scams.", "Mail"),
    ("AiImage", "ai-image", "AI Image Detector", "Analyze image noise residuals for AI generation.", "Image"),
    ("ImageMalware", "image-malware", "Image Malware", "Scan EXIF data and EOF for appended payloads.", "Image"),
]

with open("frontend/src/App.jsx", "w") as f: f.write(app_jsx)
with open("frontend/src/components/Sidebar.jsx", "w") as f: f.write(sidebar_jsx)
with open("frontend/src/components/ResultPanel.jsx", "w") as f: f.write(result_panel_jsx)
with open("frontend/src/pages/Dashboard.jsx", "w") as f: f.write(dashboard_jsx)

for comp, endp, title, desc, icon in pages_info:
    content = template_page.replace("{component_name}", comp).replace("{endpoint}", endp).replace("{title}", title).replace("{description}", desc).replace("{icon}", icon)
    with open(f"frontend/src/pages/{comp}.jsx", "w") as f:
        f.write(content)

print("Created all frontend files.")
