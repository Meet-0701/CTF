import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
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
