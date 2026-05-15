import React, { useState } from 'react';
import { GraduationCap } from 'lucide-react';
import './index.css';

function LandingPage({ onStart }) {
  const [imgError, setImgError] = useState(false);

  return (
    <div className="app-container" style={{ textAlign: 'center', padding: '4rem 2rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: '80vh' }}>
      
      {!imgError ? (
        <img 
          src="/uludag-logo.png" 
          alt="Bursa Uludağ Üniversitesi Logo" 
          style={{ width: '150px', height: '150px', marginBottom: '2rem', objectFit: 'contain' }}
          onError={() => setImgError(true)}
        />
      ) : (
        <div style={{ width: '150px', height: '150px', marginBottom: '2rem', display: 'flex', alignItems: 'center', justifyContent: 'center', backgroundColor: '#e2e8f0', borderRadius: '50%' }}>
          <GraduationCap size={80} color="var(--primary)" />
        </div>
      )}
      
      <h2 style={{ fontFamily: 'Georgia', color: 'var(--text-main)', fontSize: '1.4rem', fontWeight: 'bold', margin: '0.3rem 0' }}>T.C.</h2>
      <h1 style={{ fontFamily: 'Georgia', color: 'var(--primary)', fontSize: '1.8rem', fontWeight: 'bold', margin: '0.3rem 0' }}>BURSA ULUDAĞ ÜNİVERSİTESİ</h1>
      <h2 style={{ fontFamily: 'Georgia', color: 'var(--text-main)', fontSize: '1.4rem', fontWeight: 'bold', margin: '0.3rem 0' }}>FEN BİLİMLERİ ENSTİTÜSÜ</h2>
      <h2 style={{ fontFamily: 'Georgia', color: 'var(--text-main)', fontSize: '1.4rem', fontWeight: 'bold', margin: '0.3rem 0' }}>BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ</h2>
      
      <div style={{ margin: '3rem 0', width: '100px', height: '2px', backgroundColor: 'var(--primary)' }}></div>

      <h1 style={{ fontFamily: 'Arial', color: 'var(--primary)', fontSize: '2rem', fontWeight: 'bold', letterSpacing: '2px', marginBottom: '3rem' }}>
        BM5114 KRİPTOGRAFİ
      </h1>

      <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
        <h3 style={{ fontFamily: 'Arial', color: 'var(--text-muted)', fontSize: '1rem', fontWeight: 'normal', marginBottom: '0.5rem' }}>HAZIRLAYANLAR</h3>
        <p style={{ fontFamily: 'Arial', color: 'var(--text-main)', fontSize: '1.2rem', fontWeight: 'bold', margin: '0.3rem 0' }}>502531010 Zeynep DANIŞ</p>
        <p style={{ fontFamily: 'Arial', color: 'var(--text-main)', fontSize: '1.2rem', fontWeight: 'bold', margin: '0.3rem 0' }}>502505021 Berker ERYILMAZ</p>
      </div>

      <button 
        className="btn-primary" 
        onClick={onStart}
        style={{ padding: '1rem 3rem', fontSize: '1.2rem', borderRadius: '50px', boxShadow: '0 4px 6px rgba(30, 58, 138, 0.2)' }}
      >
        Uygulamaya Giriş Yap
      </button>

    </div>
  );
}

export default LandingPage;
