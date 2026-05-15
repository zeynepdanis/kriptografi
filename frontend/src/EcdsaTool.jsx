import { useState } from 'react';
import axios from 'axios';
import { Key, PenTool, CheckCircle, Copy, Check, FileText } from 'lucide-react';

const API_URL = import.meta.env.PROD ? '/api' : 'http://127.0.0.1:5000/api';

function EcdsaTool() {
  const [activeTab, setActiveTab] = useState('keys');
  const [message, setMessage] = useState('');
  const [privateKey, setPrivateKey] = useState('');
  const [publicKeyX, setPublicKeyX] = useState('');
  const [publicKeyY, setPublicKeyY] = useState('');
  const [signatureR, setSignatureR] = useState('');
  const [signatureS, setSignatureS] = useState('');
  
  const [logs, setLogs] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [verifyResult, setVerifyResult] = useState(null);

  const [copiedField, setCopiedField] = useState(null);

  const handleCopy = (text, field) => {
    navigator.clipboard.writeText(text);
    setCopiedField(field);
    setTimeout(() => setCopiedField(null), 2000);
  };

  const generateKeys = async () => {
    setLoading(true);
    setError('');
    setLogs('');
    try {
      const res = await axios.get(`${API_URL}/ecdsa/keys`);
      if (res.data.success) {
        setPrivateKey(res.data.privateKey);
        setPublicKeyX(res.data.publicKey.x);
        setPublicKeyY(res.data.publicKey.y);
        setLogs(res.data.logs);
      } else {
        setError(res.data.error);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Sunucuya bağlanılamadı.');
    } finally {
      setLoading(false);
    }
  };

  const signMessage = async () => {
    if (!message || !privateKey) {
      setError('Lütfen mesaj ve özel anahtarı giriniz.');
      return;
    }
    setLoading(true);
    setError('');
    setLogs('');
    try {
      const res = await axios.post(`${API_URL}/ecdsa/sign`, {
        message,
        privateKey
      });
      if (res.data.success) {
        setSignatureR(res.data.signature.r);
        setSignatureS(res.data.signature.s);
        setLogs(res.data.logs);
      } else {
        setError(res.data.error);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Sunucuya bağlanılamadı.');
    } finally {
      setLoading(false);
    }
  };

  const verifySignature = async () => {
    if (!message || !signatureR || !signatureS || !publicKeyX || !publicKeyY) {
      setError('Tüm alanları doldurmanız gerekmektedir (Mesaj, r, s, Qx, Qy).');
      return;
    }
    setLoading(true);
    setError('');
    setLogs('');
    setVerifyResult(null);
    try {
      const res = await axios.post(`${API_URL}/ecdsa/verify`, {
        message,
        r: signatureR,
        s: signatureS,
        qx: publicKeyX,
        qy: publicKeyY
      });
      if (res.data.success) {
        setVerifyResult(res.data.valid);
        setLogs(res.data.logs);
      } else {
        setError(res.data.error);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Sunucuya bağlanılamadı.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="panel">
      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'keys' ? 'active' : ''}`}
          onClick={() => { setActiveTab('keys'); setError(''); setLogs(''); }}
        >
          <Key size={20} /> Anahtar Üretimi
        </button>
        <button 
          className={`tab ${activeTab === 'sign' ? 'active' : ''}`}
          onClick={() => { setActiveTab('sign'); setError(''); setLogs(''); }}
        >
          <PenTool size={20} /> İmzalama
        </button>
        <button 
          className={`tab ${activeTab === 'verify' ? 'active' : ''}`}
          onClick={() => { setActiveTab('verify'); setError(''); setLogs(''); setVerifyResult(null); }}
        >
          <CheckCircle size={20} /> Doğrulama
        </button>
      </div>

      {activeTab === 'keys' && (
        <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
          <p style={{color: 'var(--text-muted)', fontSize: '0.95rem'}}>
            ECDSA P-256 (secp256r1) eğrisi üzerinde kriptografik olarak güvenli bir özel anahtar (d) ve buna karşılık gelen açık anahtar (Q) üretir.
          </p>
          <button className="btn-primary" onClick={generateKeys} disabled={loading}>
            {loading ? <div className="loader"></div> : 'Yeni Anahtar Çifti Üret'}
          </button>
          
          {privateKey && (
            <div className="result-container" style={{marginTop: '1rem'}}>
              <div className="result-header">
                <h3>Özel Anahtar (d) - Gizli Tutun</h3>
                <button className="copy-btn" onClick={() => handleCopy(privateKey, 'd')}>
                  {copiedField === 'd' ? <Check size={16} color="var(--success)"/> : <Copy size={16}/>} {copiedField === 'd' ? 'Kopyalandı' : 'Kopyala'}
                </button>
              </div>
              <div className="result-content" style={{fontSize: '0.85rem', color: 'var(--error)'}}>
                {privateKey}
              </div>
              
              <div className="result-header" style={{borderTop: '1px solid var(--border)'}}>
                <h3>Açık Anahtar (Q.x)</h3>
                <button className="copy-btn" onClick={() => handleCopy(publicKeyX, 'qx')}>
                  {copiedField === 'qx' ? <Check size={16} color="var(--success)"/> : <Copy size={16}/>} Kopyala
                </button>
              </div>
              <div className="result-content" style={{fontSize: '0.85rem', color: 'var(--primary)'}}>
                {publicKeyX}
              </div>

              <div className="result-header" style={{borderTop: '1px solid var(--border)'}}>
                <h3>Açık Anahtar (Q.y)</h3>
                <button className="copy-btn" onClick={() => handleCopy(publicKeyY, 'qy')}>
                  {copiedField === 'qy' ? <Check size={16} color="var(--success)"/> : <Copy size={16}/>} Kopyala
                </button>
              </div>
              <div className="result-content" style={{fontSize: '0.85rem', color: 'var(--primary)'}}>
                {publicKeyY}
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'sign' && (
        <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
          <div className="form-group">
            <label>İmzalanacak Mesaj</label>
            <textarea 
              value={message}
              onChange={e => setMessage(e.target.value)}
              placeholder="Mesajınızı buraya girin..."
              style={{minHeight: '80px'}}
            />
          </div>
          <div className="form-group">
            <label>Özel Anahtar (d - Hex)</label>
            <input 
              type="text" 
              value={privateKey}
              onChange={e => setPrivateKey(e.target.value)}
              placeholder="Özel anahtarınızı girin..."
            />
          </div>
          <button className="btn-primary" onClick={signMessage} disabled={loading}>
            {loading ? <div className="loader"></div> : 'Mesajı İmzala'}
          </button>

          {signatureR && (
            <div className="result-container" style={{marginTop: '1rem'}}>
              <div className="result-header">
                <h3>İmza Bileşeni (r)</h3>
                <button className="copy-btn" onClick={() => handleCopy(signatureR, 'r')}>
                  {copiedField === 'r' ? <Check size={16} color="var(--success)"/> : <Copy size={16}/>} Kopyala
                </button>
              </div>
              <div className="result-content" style={{fontSize: '0.85rem'}}>
                {signatureR}
              </div>

              <div className="result-header" style={{borderTop: '1px solid var(--border)'}}>
                <h3>İmza Bileşeni (s)</h3>
                <button className="copy-btn" onClick={() => handleCopy(signatureS, 's')}>
                  {copiedField === 's' ? <Check size={16} color="var(--success)"/> : <Copy size={16}/>} Kopyala
                </button>
              </div>
              <div className="result-content" style={{fontSize: '0.85rem'}}>
                {signatureS}
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'verify' && (
        <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
          <div className="form-group">
            <label>Orijinal Mesaj</label>
            <textarea 
              value={message}
              onChange={e => setMessage(e.target.value)}
              placeholder="İmzalanmış mesajı girin..."
              style={{minHeight: '60px'}}
            />
          </div>
          <div className="form-group">
            <label>İmza Bileşeni (r)</label>
            <input type="text" value={signatureR} onChange={e => setSignatureR(e.target.value)} />
          </div>
          <div className="form-group">
            <label>İmza Bileşeni (s)</label>
            <input type="text" value={signatureS} onChange={e => setSignatureS(e.target.value)} />
          </div>
          <div className="form-group">
            <label>Açık Anahtar (Q.x)</label>
            <input type="text" value={publicKeyX} onChange={e => setPublicKeyX(e.target.value)} />
          </div>
          <div className="form-group">
            <label>Açık Anahtar (Q.y)</label>
            <input type="text" value={publicKeyY} onChange={e => setPublicKeyY(e.target.value)} />
          </div>

          <button className="btn-primary" onClick={verifySignature} disabled={loading}>
            {loading ? <div className="loader"></div> : 'İmzayı Doğrula'}
          </button>

          {verifyResult !== null && (
            <div className="result-container" style={{marginTop: '1rem'}}>
              <div className="result-header" style={{backgroundColor: verifyResult ? '#dcfce7' : '#fee2e2'}}>
                <h3 style={{color: verifyResult ? 'var(--success)' : 'var(--error)'}}>
                  Doğrulama Sonucu: {verifyResult ? 'GEÇERLİ' : 'GEÇERSİZ'}
                </h3>
              </div>
              <div className="result-content">
                {verifyResult ? 
                  'İmza doğrulandı! Mesaj değiştirilmemiş ve gerçekten bu açık anahtarın sahibine ait özel anahtarla imzalanmış.' : 
                  'İmza DOĞRULANAMADI! Mesaj değiştirilmiş olabilir veya imza sahte/hatalı.'}
              </div>
            </div>
          )}
        </div>
      )}

      {error && <div className="error-message">{error}</div>}

      {logs && (
        <div className="result-container" style={{ marginTop: '1.5rem' }}>
          <div className="result-header">
            <h3><FileText size={16} style={{ display: 'inline', verticalAlign: 'middle', marginRight: '5px' }} /> Adım Adım İşlem Logları</h3>
          </div>
          <div className="result-content" style={{ fontSize: '0.9rem', color: 'var(--text-main)', maxHeight: '500px', overflowY: 'auto', backgroundColor: '#fafafa', padding: '1.5rem' }}>
            {logs.split('\n').map((line, idx) => {
              // Highlight Main Steps (e.g. ADIM 1: ANAHTAR URETIMI)
              if (line.includes('ADIM ') && !line.includes('---') && line.trim().length > 0) {
                return <h3 key={idx} style={{ color: 'var(--primary)', fontFamily: 'Arial', margin: '1rem 0 0.5rem 0', fontSize: '1.2rem', fontWeight: 'bold' }}>{line.trim()}</h3>;
              }
              // Ignore heavy separators
              if (line.includes('=====') || line.includes('*****')) {
                return <div key={idx} style={{ borderBottom: '2px solid var(--primary)', margin: '1rem 0', opacity: 0.2 }}></div>;
              }
              // Highlight Sub-steps (e.g. --- Adim 1: Mesaj ozetini al ---)
              if (line.includes('--- ') && line.includes(' ---')) {
                return <h4 key={idx} style={{ color: '#0369a1', fontFamily: 'Arial', margin: '1.5rem 0 0.5rem 0', paddingBottom: '0.4rem', borderBottom: '1px dashed var(--border)', fontSize: '1.05rem' }}>{line.replace(/---/g, '').trim()}</h4>;
              }
              // Highlight summary boxes
              if (line.includes('+---') || line.includes('| ')) {
                return <div key={idx} style={{ backgroundColor: '#f0f9ff', color: '#0f172a', fontWeight: '600', fontFamily: 'monospace', padding: '0.3rem 1rem', borderLeft: '4px solid #0284c7' }}>{line.replace(/\+/g, '').replace(/\|/g, '').trim()}</div>;
              }
              // Highlight long hex values (e.g. e = 1234abcd...)
              if (line.includes(' = ') && /[0-9a-fA-F]{10,}/.test(line)) {
                 const parts = line.split(' = ');
                 return (
                   <div key={idx} style={{ margin: '0.4rem 0', fontFamily: 'Courier New, monospace', background: '#fff', padding: '0.4rem', border: '1px solid var(--border)', borderRadius: '4px' }}>
                     <span style={{ color: 'var(--text-muted)', fontWeight: 'bold' }}>{parts[0].trim()} = </span>
                     <span style={{ color: '#059669', wordBreak: 'break-all' }}>{parts[1].trim()}</span>
                   </div>
                 );
              }
              // Highlight warning
              if (line.includes('UYARI:')) {
                return <div key={idx} style={{ color: '#b91c1c', fontWeight: 'bold', margin: '0.5rem 0' }}>{line.trim()}</div>;
              }
              
              // Normal text
              const trimmed = line.trim();
              if (!trimmed) return <div key={idx} style={{ height: '0.5rem' }}></div>;
              
              return <div key={idx} style={{ margin: '0.2rem 0', lineHeight: '1.5' }}>{trimmed}</div>;
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default EcdsaTool;
