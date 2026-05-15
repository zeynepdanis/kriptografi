import { useState } from 'react';
import axios from 'axios';
import { Lock, Unlock, Copy, Check, Shield, FileText } from 'lucide-react';
import './index.css';

const API_URL = import.meta.env.PROD ? '/api' : 'http://127.0.0.1:5000/api';

function AesTool() {
  const [activeTab, setActiveTab] = useState('encrypt');
  const [text, setText] = useState('');
  const [key, setKey] = useState('');
  const [result, setResult] = useState('');
  const [steps, setSteps] = useState('');
  const [showSteps, setShowSteps] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [copied, setCopied] = useState(false);

  const handleAction = async () => {
    if (!text || !key) {
      setError('Lütfen metin ve anahtarı giriniz.');
      return;
    }

    if (activeTab === 'decrypt' && !/^[0-9a-fA-F\s]+$/.test(text)) {
      setError('Şifreli metin hex formatında olmalıdır.');
      return;
    }

    setError('');
    setResult('');
    setSteps('');
    setLoading(true);

    try {
      const endpoint = activeTab === 'encrypt' ? '/encrypt' : '/decrypt';
      const response = await axios.post(`${API_URL}${endpoint}`, {
        text,
        key,
        showSteps
      });

      if (response.data.success) {
        setResult(response.data.result);
        if (response.data.steps) {
          setSteps(response.data.steps);
        }
      } else {
        setError(response.data.error || 'Bir hata oluştu');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Sunucuya bağlanılamadı. Backend çalışıyor mu?');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(result);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="panel">
      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'encrypt' ? 'active' : ''}`}
          onClick={() => { setActiveTab('encrypt'); setResult(''); setSteps(''); setError(''); }}
        >
          <Lock size={20} /> Şifrele
        </button>
        <button 
          className={`tab ${activeTab === 'decrypt' ? 'active' : ''}`}
          onClick={() => { setActiveTab('decrypt'); setResult(''); setSteps(''); setError(''); }}
        >
          <Unlock size={20} /> Şifre Çöz
        </button>
      </div>

      <div className="form-group">
        <label>
          {activeTab === 'encrypt' ? 'Düz Metin' : 'Şifreli Metin (Hex)'}
        </label>
        <textarea 
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={activeTab === 'encrypt' ? "Şifrelenecek metni giriniz..." : "Çözülecek hex formatındaki veriyi giriniz..."}
        />
      </div>

      <div className="form-group">
        <label>
          Gizli Anahtar
          <span className={`char-count ${key.length >= 16 ? 'valid' : ''}`}>
            {key.length}/16 {key.length < 16 && '(Otomatik tamamlanır)'}
          </span>
        </label>
        <input 
          type="text" 
          value={key}
          onChange={(e) => setKey(e.target.value)}
          placeholder="Gizli anahtarınızı giriniz..."
          maxLength={32}
        />
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginTop: '0.5rem' }}>
        <input 
          type="checkbox" 
          id="showStepsToggle" 
          checked={showSteps} 
          onChange={(e) => setShowSteps(e.target.checked)} 
          style={{ width: 'auto', padding: 0 }}
        />
        <label htmlFor="showStepsToggle" style={{ display: 'inline', color: 'var(--text-main)', cursor: 'pointer', fontSize: '0.95rem' }}>
          Adım adım işlemleri göster
        </label>
      </div>

      {error && <div className="error-message">{error}</div>}

      <button 
        className="btn-primary" 
        onClick={handleAction}
        disabled={loading}
      >
        {loading ? (
          <div className="loader"></div>
        ) : (
          <>
            {activeTab === 'encrypt' ? <Shield size={22} /> : <Unlock size={22} />}
            {activeTab === 'encrypt' ? 'Şifrele' : 'Şifreyi Çöz'}
          </>
        )}
      </button>

      {result && (
        <div className="result-container">
          <div className="result-header">
            <h3>{activeTab === 'encrypt' ? 'Şifreli Metin (Hex)' : 'Çözülen Metin'}</h3>
            <button className="copy-btn" onClick={copyToClipboard}>
              {copied ? <Check size={16} color="var(--success)" /> : <Copy size={16} />}
              {copied ? 'Kopyalandı!' : 'Kopyala'}
            </button>
          </div>
          <div className="result-content">
            {result}
          </div>
        </div>
      )}

      {steps && steps.length > 0 && (
        <div className="result-container" style={{ marginTop: '1.5rem' }}>
          <div className="result-header">
            <h3><FileText size={16} style={{ display: 'inline', verticalAlign: 'middle', marginRight: '5px' }} /> Adım Adım İşlemler</h3>
          </div>
          <div className="result-content steps-wrapper" style={{ backgroundColor: '#fafafa', padding: '1.5rem', maxHeight: '600px', overflowY: 'auto' }}>
            {Array.isArray(steps) ? steps.map((block, bIdx) => (
              <div key={bIdx} className="steps-container">
                <h4 style={{
                  fontFamily: 'Arial', color: 'var(--primary)', 
                  borderBottom: '2px solid var(--primary)', 
                  paddingBottom: '0.5rem', marginBottom: '1rem',
                  fontSize: '1.2rem', fontWeight: 'bold'
                }}>
                  BLOK {block.block}
                </h4>
                {block.steps.map((step, sIdx) => (
                  <div key={sIdx} className="step-card" style={{
                    backgroundColor: '#fff', borderRadius: '8px', 
                    border: '1px solid #cbd5e1', boxShadow: '0 2px 4px rgba(0,0,0,0.05)',
                    padding: '1.25rem', display: 'flex', flexDirection: 'column', gap: '1rem'
                  }}>
                    <div className="step-header" style={{ borderBottom: '1px dashed #cbd5e1', paddingBottom: '0.5rem', marginBottom: '0' }}>
                      <div className="step-title" style={{ color: '#0369a1', fontSize: '1.1rem' }}>{step.title}</div>
                      {step.description && <div className="step-desc" style={{ color: '#475569', marginTop: '0.3rem' }}>{step.description}</div>}
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'center', backgroundColor: '#f8fafc', padding: '1rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                      <div className="matrix-grid" style={{ borderRadius: '4px', overflow: 'hidden' }}>
                        {step.matrix.map((row, rIdx) => 
                          row.map((cell, cIdx) => (
                            <div key={`${rIdx}-${cIdx}`} className="matrix-cell" style={{ color: '#059669', minWidth: '3.5rem' }}>{cell}</div>
                          ))
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )) : (
              <pre>{steps}</pre>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default AesTool;
