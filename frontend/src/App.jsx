import { useState } from 'react';
import { Shield, Key } from 'lucide-react';
import AesTool from './AesTool';
import EcdsaTool from './EcdsaTool';
import LandingPage from './LandingPage';
import './index.css';

function App() {
  const [hasStarted, setHasStarted] = useState(false);
  const [activeAppTab, setActiveAppTab] = useState('aes');

  if (!hasStarted) {
    return <LandingPage onStart={() => setHasStarted(true)} />;
  }

  return (
    <div className="app-container">
      <div className="header">
        <h1 className="title">Kriptografi Simülasyon Aracı</h1>
        <p className="subtitle">AES-128 Şifreleme ve ECDSA P-256 Dijital İmza Algoritmaları</p>
      </div>

      <div style={{ display: 'flex', gap: '1rem', marginBottom: '2rem' }}>
        <button 
          style={{
            flex: 1, padding: '1rem', cursor: 'pointer', fontSize: '1.1rem', fontWeight: 'bold', fontFamily: 'Arial',
            backgroundColor: activeAppTab === 'aes' ? 'var(--primary)' : 'var(--surface)',
            color: activeAppTab === 'aes' ? '#fff' : 'var(--text-main)',
            border: `1px solid ${activeAppTab === 'aes' ? 'var(--primary)' : 'var(--border)'}`,
            borderRadius: '4px',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem'
          }}
          onClick={() => setActiveAppTab('aes')}
        >
          <Shield size={22} /> AES-128 Şifreleme
        </button>
        <button 
          style={{
            flex: 1, padding: '1rem', cursor: 'pointer', fontSize: '1.1rem', fontWeight: 'bold', fontFamily: 'Arial',
            backgroundColor: activeAppTab === 'ecdsa' ? 'var(--primary)' : 'var(--surface)',
            color: activeAppTab === 'ecdsa' ? '#fff' : 'var(--text-main)',
            border: `1px solid ${activeAppTab === 'ecdsa' ? 'var(--primary)' : 'var(--border)'}`,
            borderRadius: '4px',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem'
          }}
          onClick={() => setActiveAppTab('ecdsa')}
        >
          <Key size={22} /> ECDSA Dijital İmza
        </button>
      </div>

      {activeAppTab === 'aes' ? <AesTool /> : <EcdsaTool />}
    </div>
  );
}

export default App;
