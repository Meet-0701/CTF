import { NavLink } from 'react-router-dom';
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
