import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import { Html5Qrcode, Html5QrcodeSupportedFormats } from "html5-qrcode";

const API_BASE = 'http://localhost:8000/api';

export default function App() {
  const [currentPage, setCurrentPage] = useState('products'); // 'products' | 'product-detail' | 'preservatives' | 'detail' | 'compare' | 'about' | 'chat'
  
  // State for Additives
  const [selectedId, setSelectedId] = useState(null); // INS Code or ID
  const [preservatives, setPreservatives] = useState([]);
  const [detail, setDetail] = useState(null);

  // State for Products
  const [searchQuery, setSearchQuery] = useState('');
  const [products, setProducts] = useState([]);
  const [selectedProductId, setSelectedProductId] = useState(null);
  const [productDetail, setProductDetail] = useState(null);
  const [showBreakdown, setShowBreakdown] = useState(false);

  // State for Comparison
  const [compareBucket, setCompareBucket] = useState([]); // Array of product objects

  // Shared state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // State for Barcode Input
  const [barcodeInput, setBarcodeInput] = useState('');
  const [scanMessage, setScanMessage] = useState('');

  // State for Camera Scanner
  const [cameraActive, setCameraActive] = useState(false);
  const [scannerSupported, setScannerSupported] = useState(true);
  const scannerRef = useRef(null);



  // State for RAG Chat
  const [chatMessages, setChatMessages] = useState([
    {
      role: 'model',
      content: 'Hello! I am ScanSafe AI. Ask me about any packaged food product, chemical additive, or safety benchmarks, and I will analyze the toxicological data for you.'
    }
  ]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [selectedChatProduct, setSelectedChatProduct] = useState(null);


  // Fetch preservatives on mount
  useEffect(() => {
    fetchPreservatives();
    fetchProducts();
  }, []);

  // Cleanup camera stream when navigating away from products view
  useEffect(() => {
    if (currentPage !== 'products') {
      stopCamera();
    }
  }, [currentPage]);

  // Fetch detailed preservative view
  useEffect(() => {
    if (currentPage === 'detail' && selectedId) {
      fetchPreservativeDetail(selectedId);
    }

  }, [currentPage, selectedId]);

  // Fetch detailed product view
  useEffect(() => {
    if (currentPage === 'product-detail' && selectedProductId) {
      fetchProductDetail(selectedProductId);
    }
  }, [currentPage, selectedProductId]);

  const fetchPreservatives = async () => {
    try {
      const res = await fetch(`${API_BASE}/preservatives`);
      if (res.ok) {
        const data = await res.json();
        setPreservatives(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchProducts = async (query = '') => {
    setLoading(true);
    setError(null);
    try {
      const url = query ? `${API_BASE}/products?query=${encodeURIComponent(query)}` : `${API_BASE}/products`;
      const res = await fetch(url);
      if (!res.ok) throw new Error('Failed to fetch products.');
      const data = await res.json();
      setProducts(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchPreservativeDetail = async (idOrIns) => {
    setLoading(true);
    setError(null);
    setDetail(null);
    try {
      const res = await fetch(`${API_BASE}/preservatives/${encodeURIComponent(idOrIns)}`);
      if (!res.ok) throw new Error('Failed to load additive details.');
      const data = await res.json();
      setDetail(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchProductDetail = async (id) => {
    setLoading(true);
    setError(null);
    setProductDetail(null);
    setShowBreakdown(false);
    try {
      const res = await fetch(`${API_BASE}/products/${id}`);
      if (!res.ok) throw new Error('Failed to load product details.');
      const data = await res.json();
      setProductDetail(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const executeBarcodeScan = async (code) => {
    if (!code || !code.trim()) return;
    const cleanCode = code.trim();
    setLoading(true);
    setError(null);
    setScanMessage(`Resolving barcode ${cleanCode} (checking cache and Open Food Facts)...`);
    try {
      const res = await fetch(`${API_BASE}/barcode/${cleanCode}`);
      if (!res.ok) {
        throw new Error(`Barcode ${cleanCode} not found in directories. Please try a different product or consult ScanSafe AI.`);
      }
      const data = await res.json();
      setProductDetail(data);
      setSelectedProductId(data.id);
      setCurrentPage('product-detail');
      setBarcodeInput('');
      setScanMessage('');
    } catch (err) {
      setError(err.message);
      setScanMessage('');
    } finally {
      setLoading(false);
    }
  };

  const handleBarcodeScan = (e) => {
    e.preventDefault();
    executeBarcodeScan(barcodeInput);
  };

  const startCamera = async () => {
    setError(null);
    const hasMedia = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
    setScannerSupported(hasMedia);
    
    if (!hasMedia) {
      setError("Camera access is not supported by your browser/connection (requires HTTPS or localhost).");
      setCameraActive(true);
      return;
    }

    setCameraActive(true);

    // Wait for the scanner-reader div to mount in the DOM
    setTimeout(async () => {
      try {
        if (!document.getElementById("scanner-reader")) {
          console.error("Scanner reader element not found in DOM.");
          return;
        }

        const scanner = new Html5Qrcode("scanner-reader");
        scannerRef.current = scanner;

        await scanner.start(
          { facingMode: "environment" },
          {
            fps: 15,
            qrbox: (width, height) => {
              const size = Math.min(width, height, 220);
              return { width: size, height: size };
            },
            formatsToSupport: [
              Html5QrcodeSupportedFormats.EAN_13,
              Html5QrcodeSupportedFormats.EAN_8,
              Html5QrcodeSupportedFormats.UPC_A,
              Html5QrcodeSupportedFormats.UPC_E,
              Html5QrcodeSupportedFormats.CODE_128,
              Html5QrcodeSupportedFormats.CODE_39,
              Html5QrcodeSupportedFormats.QR_CODE
            ]
          },
          (decodedText) => {
            // Found a barcode!
            stopCamera();
            executeBarcodeScan(decodedText);
          },
          (errorMessage) => {
            // Frame analysis error (silent)
          }
        );
      } catch (err) {
        console.error("Failed to start Html5Qrcode:", err);
        setError(`Unable to access camera: ${err.message || err}. Showing simulator options.`);
      }
    }, 200);
  };

  const stopCamera = async () => {
    if (scannerRef.current) {
      try {
        if (scannerRef.current.isScanning) {
          await scannerRef.current.stop();
        }
      } catch (err) {
        console.error("Error stopping scanner:", err);
      }
      scannerRef.current = null;
    }
    setCameraActive(false);
  };



  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchProducts(searchQuery);
  };


  const navigateToPreservative = (insCode) => {
    setSelectedId(insCode);
    setCurrentPage('detail');
  };

  const triggerAutoChatMessage = (initialPrompt, productId) => {
    const userMsg = { role: 'user', content: initialPrompt };
    setChatMessages([
      {
        role: 'model',
        content: 'Hello! I am ScanSafe AI. Ask me about any packaged food product, chemical additive, or safety benchmarks, and I will analyze the toxicological data for you.'
      },
      userMsg
    ]);
    setChatLoading(true);
    
    fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        message: initialPrompt,
        selected_product_id: productId
      })
    })
    .then(res => {
      if (!res.ok) throw new Error('Failed to get response from AI.');
      return res.json();
    })
    .then(data => {
      setChatMessages(prev => [
        ...prev,
        {
          role: 'model',
          content: data.reply,
          context: data.context
        }
      ]);
    })
    .catch(err => {
      setChatMessages(prev => [
        ...prev,
        {
          role: 'model',
          content: `⚠️ Error: ${err.message}`
        }
      ]);
    })
    .finally(() => {
      setChatLoading(false);
    });
  };

  const handleConsultAI = (product) => {
    const initialPrompt = `Can you tell me about the safety of ${product.brand} ${product.name} and suggest healthier alternatives?`;
    setSelectedChatProduct(product);
    setCurrentPage('chat');
    triggerAutoChatMessage(initialPrompt, product.id);
  };

  const handleSendChatMessage = async (e) => {
    if (e) e.preventDefault();
    if (!chatInput.trim()) return;
    
    const msgText = chatInput;
    setChatInput('');
    
    const newMessages = [...chatMessages, { role: 'user', content: msgText }];
    setChatMessages(newMessages);
    setChatLoading(true);
    
    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          message: msgText,
          selected_product_id: selectedChatProduct ? selectedChatProduct.id : null
        })
      });
      
      if (!res.ok) throw new Error('Failed to get response from AI.');
      const data = await res.json();
      
      setChatMessages([
        ...newMessages,
        {
          role: 'model',
          content: data.reply,
          context: data.context
        }
      ]);
    } catch (err) {
      setChatMessages([
        ...newMessages,
        {
          role: 'model',
          content: `⚠️ Error: ${err.message}`
        }
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const renderMarkdown = (text) => {
    if (!text) return '';
    const lines = text.split('\n');
    return lines.map((line, i) => {
      let processedLine = line;
      let isBullet = false;
      let isHeader = false;
      let headerLevel = 0;
      
      const trimmed = line.trim();
      if (trimmed.startsWith('### ')) {
        processedLine = trimmed.substring(4);
        isHeader = true;
        headerLevel = 3;
      } else if (trimmed.startsWith('## ')) {
        processedLine = trimmed.substring(3);
        isHeader = true;
        headerLevel = 2;
      } else if (trimmed.startsWith('# ')) {
        processedLine = trimmed.substring(2);
        isHeader = true;
        headerLevel = 1;
      } else if (trimmed.startsWith('* ') || trimmed.startsWith('- ')) {
        processedLine = trimmed.substring(2);
        isBullet = true;
      }
      
      const boldRegex = /\*\*(.*?)\*\*/g;
      const elements = [];
      let lastIndex = 0;
      let match;
      
      while ((match = boldRegex.exec(processedLine)) !== null) {
        if (match.index > lastIndex) {
          elements.push(processedLine.substring(lastIndex, match.index));
        }
        elements.push(<strong key={match.index}>{match[1]}</strong>);
        lastIndex = boldRegex.lastIndex;
      }
      if (lastIndex < processedLine.length) {
        elements.push(processedLine.substring(lastIndex));
      }
      
      if (isHeader) {
        const headerStyle = {
          marginTop: '1.25rem',
          marginBottom: '0.5rem',
          fontWeight: 700,
          color: 'var(--text-primary)',
          fontSize: headerLevel === 1 ? '1.5rem' : headerLevel === 2 ? '1.25rem' : '1.1rem',
          lineHeight: 1.3
        };
        return <div key={i} style={headerStyle}>{elements}</div>;
      }
      if (isBullet) {
        return <li key={i} style={{ marginLeft: '1rem', listStyleType: 'disc', marginBottom: '0.25rem' }}>{elements}</li>;
      }
      return <p key={i} style={{ marginBottom: '0.5rem', minHeight: '1rem' }}>{elements}</p>;
    });
  };


  const toggleCompare = (product) => {
    const exists = compareBucket.some(p => p.id === product.id);
    if (exists) {
      setCompareBucket(compareBucket.filter(p => p.id !== product.id));
    } else {
      if (compareBucket.length >= 3) {
        alert('You can compare a maximum of 3 products at a time.');
        return;
      }
      setCompareBucket([...compareBucket, product]);
    }
  };

  // Helper for risk colors
  const getTierClass = (tier) => {
    const t = tier ? tier.toLowerCase() : '';
    if (t.includes('low')) return 'risk-low';
    if (t.includes('moderate')) return 'risk-moderate';
    if (t.includes('high')) return 'risk-high';
    return 'risk-severe';
  };

  return (
    <div className="app-container">
      <header className="header">
        <div className="header-content">
          <div className="logo" onClick={() => { setCurrentPage('products'); setSelectedProductId(null); }}>
            <span>ScanSafe</span>
            <span className="logo-badge">INDIA</span>
          </div>
          <nav className="nav-links">
            <span 
              className={`nav-link ${currentPage === 'products' || currentPage === 'product-detail' ? 'active' : ''}`}
              onClick={() => { setCurrentPage('products'); setSelectedProductId(null); }}
            >
              Search Products
            </span>
            <span 
              className={`nav-link ${currentPage === 'preservatives' || currentPage === 'detail' ? 'active' : ''}`}
              onClick={() => { setCurrentPage('preservatives'); setSelectedId(null); }}
            >
              Additives Index
            </span>
            <span 
              className={`nav-link ${currentPage === 'compare' ? 'active' : ''}`}
              onClick={() => setCurrentPage('compare')}
            >
              Compare ({compareBucket.length})
            </span>
            <span 
              className={`nav-link ${currentPage === 'chat' ? 'active' : ''}`}
              onClick={() => setCurrentPage('chat')}
            >
              ScanSafe AI Chat
            </span>
            <span 
              className={`nav-link ${currentPage === 'about' ? 'active' : ''}`}
              onClick={() => setCurrentPage('about')}
            >
              Methodology
            </span>
          </nav>
        </div>
      </header>

      <main className="main-content">
        {error && (() => {
          const isNotFound = error.toLowerCase().includes('not found') || error.toLowerCase().includes('barcode');
          const failedBarcode = barcodeInput || '';
          return (
            <div className="card animated-fade-in" style={{ borderColor: isNotFound ? 'rgba(245,158,11,0.3)' : 'var(--color-severe)', marginBottom: '2rem', backgroundColor: isNotFound ? 'rgba(245,158,11,0.03)' : undefined }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <h3 style={{ color: isNotFound ? 'var(--color-moderate)' : 'var(--color-severe)', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  {isNotFound ? '⚠️ Product Not Found' : '⛔ Error'}
                </h3>
                <button style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', fontSize: '1.2rem', lineHeight: 1 }} onClick={() => setError(null)}>×</button>
              </div>
              <p style={{ color: 'var(--text-secondary)', marginBottom: isNotFound ? '1.25rem' : '1rem', fontSize: '0.9rem' }}>{error}</p>
              {isNotFound && (
                <div>
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginBottom: '0.75rem', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                    📝 Submit this product to our database
                  </p>
                  <form
                    onSubmit={async (e) => {
                      e.preventDefault();
                      const fd = new FormData(e.target);
                      try {
                        const res = await fetch(`${API_BASE}/products/submit-missing`, {
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({
                            barcode: fd.get('barcode'),
                            product_name: fd.get('product_name'),
                            brand: fd.get('brand'),
                            ingredients_raw_text: fd.get('ingredients_raw_text')
                          })
                        });
                        const data = await res.json();
                        if (data.success) {
                          setError(null);
                          setSelectedProductId(data.product_id);
                          setCurrentPage('product-detail');
                          setProductDetail(null);
                        } else {
                          setError(data.message || 'Submission failed.');
                        }
                      } catch (err) {
                        setError('Failed to submit product: ' + err.message);
                      }
                    }}
                    style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}
                  >
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.6rem' }}>
                      <input name="barcode" defaultValue={failedBarcode} placeholder="Barcode *" className="input-field" required style={{ fontSize: '0.85rem', padding: '0.5rem 0.75rem' }} />
                      <input name="product_name" placeholder="Product Name *" className="input-field" required style={{ fontSize: '0.85rem', padding: '0.5rem 0.75rem' }} />
                      <input name="brand" placeholder="Brand (optional)" className="input-field" style={{ fontSize: '0.85rem', padding: '0.5rem 0.75rem' }} />
                    </div>
                    <textarea name="ingredients_raw_text" placeholder="Ingredients list (paste from label) — optional but improves accuracy" className="input-field" rows={3} style={{ fontSize: '0.82rem', padding: '0.5rem 0.75rem', resize: 'vertical', fontFamily: 'var(--font-body)' }} />
                    <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.25rem' }}>
                      <button type="submit" className="btn btn-primary" style={{ fontSize: '0.85rem', padding: '0.5rem 1.2rem' }}>
                        Submit Product &rarr;
                      </button>
                      <button type="button" className="btn btn-secondary" style={{ fontSize: '0.85rem', padding: '0.5rem 1rem' }} onClick={() => setError(null)}>
                        Dismiss
                      </button>
                    </div>
                  </form>
                </div>
              )}
              {!isNotFound && (
                <button className="btn btn-secondary" onClick={() => setError(null)} style={{ marginTop: '0.5rem' }}>
                  Dismiss
                </button>
              )}
            </div>
          );
        })()}

        {loading && (
          <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-secondary)' }}>
            <div style={{ marginBottom: '1rem' }}>{scanMessage || 'Processing request...'}</div>
            <div style={{ width: '50px', height: '50px', border: '5px solid var(--border-color)', borderTopColor: 'var(--color-accent)', borderRadius: '50%', animation: 'spin 1s linear infinite', margin: '0 auto' }}></div>
          </div>
        )}

        {!loading && currentPage === 'products' && (
          <div className="animated-fade-in">
            {/* Landing Hero */}
            <div style={{ marginBottom: '3rem', textAlign: 'center' }}>
              <h1 style={{ fontSize: '3rem', marginBottom: '0.75rem', fontWeight: 800, background: 'linear-gradient(to right, #f3f4f6, #9ca3af)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                Toxicological Transparency Score
              </h1>
              <p style={{ color: 'var(--text-secondary)', maxWidth: '650px', margin: '0 auto', fontSize: '1.05rem', lineHeight: 1.6 }}>
                Scan barcodes or search packaged food products to reveal cumulative chemical risk scores based on FSSAI permissible thresholds, WHO safety limits, and lab-tested assays.
              </p>
              <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'center', flexWrap: 'wrap', marginTop: '1rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                <span>🛡️ FSSAI Reference limits</span>
                <span>•</span>
                <span>🧪 RBC Hemolysis / Germination tested</span>
                <span>•</span>
                <span>🧬 22 additives monitored</span>
              </div>
            </div>

            {/* Inputs Block */}
            <div className="grid-2" style={{ marginBottom: '2.5rem' }}>
              {/* Barcode Lookup */}
              <div className="card">
                <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span>📷</span> Barcode Camera Search
                </h3>
                
                {cameraActive ? (
                  <div>
                    <div className="scanner-viewport" style={{ minHeight: '220px' }}>
                      <div id="scanner-reader" style={{ width: '100%', minHeight: '220px', background: '#000', overflow: 'hidden' }}></div>
                      <div className="scanner-laser"></div>
                      <div className="scanner-target"></div>
                    </div>
                    
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginTop: '1rem' }}>
                      {!scannerSupported && (
                        <div style={{ color: 'var(--color-severe)', fontSize: '0.8rem', background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.2)', borderRadius: 'var(--radius-sm)', padding: '0.5rem', marginBottom: '0.5rem', textAlign: 'center' }}>
                          ⚠️ Camera access is not supported by your browser or connection (requires HTTPS or localhost). Please use the simulation dropdown below or type the barcode manually.
                        </div>
                      )}
                      
                      <button 
                        className="btn btn-secondary" 
                        type="button"
                        onClick={stopCamera}
                        style={{ width: '100%' }}
                      >
                        🚫 Close Camera
                      </button>
                      
                      <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '0.75rem' }}>
                        <label style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>
                          Simulate scanning a real Indian barcode:
                        </label>
                        <select 
                          className="input-field" 
                          onChange={(e) => {
                            if (e.target.value) {
                              stopCamera();
                              executeBarcodeScan(e.target.value);
                            }
                          }}
                          defaultValue=""
                          style={{ width: '100%', cursor: 'pointer' }}
                        >
                          <option value="" disabled>-- Select a product to simulate scan --</option>
                          <option value="8901491101836">Kurkure - Masala Munch (Avoid - score 100)</option>
                          <option value="8902083002014">Real Fruit Juice - Mixed Fruit (High Concern - score 60)</option>
                          <option value="8901719114174">Maggi - 2-Minute Noodles (Low Concern - score 30)</option>
                          <option value="8901058002246">Britannia - Marie Gold (Low Concern - score 30)</option>
                          <option value="8901262150117">Haldiram's - Bhujia Sev (Low Concern - score 0)</option>
                        </select>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1.25rem' }}>
                      Scan a product's barcode using your device camera or enter the barcode digits manually below.
                    </p>
                    
                    <button 
                      className="btn btn-primary" 
                      type="button" 
                      onClick={startCamera}
                      style={{ width: '100%', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}
                    >
                      📷 Open Camera Scanner
                    </button>
                    
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem' }}>
                      <hr style={{ flexGrow: 1, border: 'none', borderTop: '1px solid var(--border-color)' }} />
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>OR ENTER MANUALLY</span>
                      <hr style={{ flexGrow: 1, border: 'none', borderTop: '1px solid var(--border-color)' }} />
                    </div>

                    <form onSubmit={handleBarcodeScan} style={{ display: 'flex', gap: '0.75rem' }}>
                      <input 
                        type="text" 
                        placeholder="Enter Barcode (e.g. 8901491101836)" 
                        className="input-field"
                        value={barcodeInput}
                        onChange={(e) => setBarcodeInput(e.target.value)}
                      />
                      <button className="btn btn-secondary" type="submit">Scan</button>
                    </form>
                  </div>
                )}
              </div>


              {/* Text Search */}
              <div className="card">
                <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span>🔍</span> Search Catalog
                </h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1.25rem' }}>
                  Search by product name, brand name, or category keywords (e.g., Kurkure, Tropicana, Haldiram's).
                </p>
                <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '0.75rem' }}>
                  <input 
                    type="text" 
                    placeholder="Search by name, brand..." 
                    className="input-field"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                  <button className="btn btn-secondary" type="submit">Search</button>
                </form>
              </div>
            </div>

            {/* Results Grid */}
            <h2 style={{ fontSize: '1.5rem', marginBottom: '1.25rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
              Products Directory
            </h2>
            {products.length === 0 ? (
              <div className="card" style={{ textAlign: 'center', color: 'var(--text-secondary)', padding: '3rem' }}>
                No products loaded. Try searching or scan a barcode like <code>8901491101836</code> (Kurkure) or <code>8902083002014</code> (Real Juice).
              </div>
            ) : (
              <div className="grid-3">
                {products.map((p) => {
                  const scoreObj = p.risk_score;
                  const isCompared = compareBucket.some(cb => cb.id === p.id);
                  const tierColor = (() => {
                    const t = (scoreObj?.score_tier||'').toLowerCase();
                    if (t.includes('low')) return 'var(--color-low)';
                    if (t.includes('moderate')) return 'var(--color-moderate)';
                    if (t.includes('high')) return 'var(--color-high)';
                    return 'var(--color-avoid)';
                  })();
                  return (
                    <div key={p.id} className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', transition: 'transform 0.2s ease, box-shadow 0.2s ease' }}
                      onMouseEnter={e => { e.currentTarget.style.transform='translateY(-2px)'; e.currentTarget.style.boxShadow='0 8px 24px rgba(0,0,0,0.2)'; }}
                      onMouseLeave={e => { e.currentTarget.style.transform=''; e.currentTarget.style.boxShadow=''; }}
                    >
                      <div>
                        {/* Card Header */}
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{p.brand}</span>
                          {scoreObj && (
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                              <span style={{ fontSize: '1rem', fontWeight: 800, color: tierColor }}>{Math.round(scoreObj.score_value)}</span>
                              <span className={`risk-badge ${getTierClass(scoreObj.score_tier)}`} style={{ fontSize: '0.65rem', padding: '0.15rem 0.5rem' }}>
                                {scoreObj.score_tier}
                              </span>
                            </div>
                          )}
                        </div>
                        {/* Product Name */}
                        <h3
                          style={{ fontSize: '1.15rem', marginBottom: '0.5rem', cursor: 'pointer', color: 'var(--text-primary)', lineHeight: 1.3 }}
                          onClick={() => { setSelectedProductId(p.id); setCurrentPage('product-detail'); }}
                        >
                          {p.name}
                        </h3>
                        {/* Category chip */}
                        <span style={{ display: 'inline-block', fontSize: '0.72rem', color: 'var(--text-muted)', backgroundColor: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-color)', borderRadius: '20px', padding: '0.1rem 0.6rem', marginBottom: '0.75rem' }}>
                          {p.category || 'Uncategorized'}
                        </span>
                        {/* Ingredient snippet */}
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem', marginBottom: '1rem', display: '-webkit-box', WebkitLineClamp: '2', WebkitBoxOrient: 'vertical', overflow: 'hidden', lineHeight: 1.5 }}>
                          {p.ingredients_raw_text || 'No ingredients listed.'}
                        </p>
                      </div>
                      {/* Actions */}
                      <div style={{ display: 'flex', gap: '0.5rem', borderTop: '1px solid var(--border-color)', paddingTop: '1rem', marginTop: '0.5rem' }}>
                        <button
                          className="btn btn-secondary"
                          style={{ flex: 1, padding: '0.45rem', fontSize: '0.8rem' }}
                          onClick={() => { setSelectedProductId(p.id); setCurrentPage('product-detail'); }}
                        >
                          View Details →
                        </button>
                        <button
                          className={`btn ${isCompared ? 'btn-primary' : 'btn-secondary'}`}
                          style={{ padding: '0.45rem 0.8rem', fontSize: '0.8rem', minWidth: '75px' }}
                          onClick={() => toggleCompare(p)}
                          title={isCompared ? 'Remove from comparison' : 'Add to comparison'}
                        >
                          {isCompared ? '✓ Added' : '+ Compare'}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {!loading && currentPage === 'product-detail' && productDetail && (
          <div className="animated-fade-in">
            <button 
              className="btn btn-secondary" 
              onClick={() => { setCurrentPage('products'); setSelectedProductId(null); }}
              style={{ marginBottom: '2rem' }}
            >
              &larr; Back to Products
            </button>

            {/* Product Overview Header Card */}
            <div className="card" style={{ marginBottom: '2rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1.5rem' }}>
                <div>
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                    {productDetail.brand}
                  </span>
                  <h1 style={{ fontSize: '2.5rem', marginTop: '0.25rem', marginBottom: '0.5rem' }}>{productDetail.name}</h1>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '1rem' }}>
                    <strong>Category:</strong> {productDetail.category} | <strong>Barcode:</strong> {productDetail.barcode}
                  </p>
                  <button 
                    className="btn btn-primary"
                    style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.6rem 1.2rem', fontSize: '0.9rem', marginTop: '1rem' }}
                    onClick={() => handleConsultAI(productDetail)}
                  >
                    💬 Consult AI about this product
                  </button>
                </div>
                
                {productDetail.risk_score && (
                  <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', backgroundColor: 'rgba(255,255,255,0.03)', padding: '1.5rem', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-color)' }}>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600, letterSpacing: '0.05em', marginBottom: '0.5rem' }}>
                      CUMULATIVE RISK SCORE
                    </span>
                    <div 
                      style={{ 
                        width: '80px', 
                        height: '80px', 
                        borderRadius: '50%', 
                        border: '5px solid var(--border-color)', 
                        display: 'flex', 
                        alignItems: 'center', 
                        justifyContent: 'center', 
                        fontSize: '1.5rem', 
                        fontWeight: 800, 
                        color: (() => {
                          const t = (productDetail.risk_score.score_tier || '').toLowerCase();
                          if (t.includes('low')) return 'var(--color-low)';
                          if (t.includes('moderate')) return 'var(--color-moderate)';
                          if (t.includes('high')) return 'var(--color-high)';
                          return 'var(--color-avoid)';
                        })(),
                        boxShadow: `0 0 20px rgba(99, 102, 241, 0.1)`, 
                        marginBottom: '0.5rem'
                      }}
                    >
                      {Math.round(productDetail.risk_score.score_value)}
                    </div>
                    <span className={`risk-badge ${getTierClass(productDetail.risk_score.score_tier)}`}>
                      {productDetail.risk_score.score_tier}
                    </span>
                    <a href="#breakdown" onClick={() => setShowBreakdown(true)} style={{ fontSize: '0.75rem', marginTop: '0.75rem', textDecoration: 'underline' }}>
                      How is this calculated?
                    </a>
                  </div>
                )}
              </div>
            </div>

            {/* Ingredients & Detected Preservatives Card */}
            <div className="grid-2" style={{ marginBottom: '2rem' }}>
              <div className="card">
                <h3 className="detail-section-title">Ingredients List</h3>
                {!productDetail.ingredients_raw_text || productDetail.ingredients_raw_text.trim() === "" ? (
                  <div style={{ backgroundColor: 'rgba(245, 158, 11, 0.05)', border: '1px solid rgba(245, 158, 11, 0.2)', padding: '1.25rem', borderRadius: 'var(--radius-md)', color: 'var(--text-secondary)' }}>
                    <p style={{ color: 'var(--color-moderate)', fontWeight: 600, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                      ⚠️ Missing Ingredients Data
                    </p>
                    <p style={{ fontSize: '0.85rem', lineHeight: 1.5, marginBottom: '1rem' }}>
                      We couldn't retrieve the ingredients list for this product. A cumulative risk score of <strong>0</strong> is shown, but this may be incomplete. You can use <strong>Consult AI</strong> below to check safety.
                    </p>
                    <button
                      className="btn btn-secondary"
                      style={{ fontSize: '0.8rem', padding: '0.4rem 0.8rem' }}
                      onClick={() => handleConsultAI(productDetail)}
                    >
                      Ask AI to Analyze Product &rarr;
                    </button>
                  </div>
                ) : (
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: 1.6, padding: '1rem', backgroundColor: 'rgba(255,255,255,0.02)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border-color)' }}>
                    {productDetail.ingredients_raw_text}
                  </p>
                )}
              </div>

              <div className="card">
                <h3 className="detail-section-title">Detected Additives ({productDetail.preservatives.length})</h3>
                {!productDetail.ingredients_raw_text || productDetail.ingredients_raw_text.trim() === "" ? (
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem', fontStyle: 'italic' }}>
                    Cannot detect additives without ingredients list.
                  </p>
                ) : productDetail.preservatives.length === 0 ? (
                  <p style={{ color: 'var(--color-low)', fontSize: '0.95rem', fontWeight: 600 }}>
                    ✅ No flagged chemical preservatives or food additives monitored in our database were detected in this product.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                      The following additives were automatically extracted and mapped to our toxicity profiles:
                    </p>
                    {productDetail.preservatives.map((pres) => (
                      <div 
                        key={pres.id} 
                        style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.75rem 1rem', backgroundColor: 'rgba(255,255,255,0.03)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)', cursor: 'pointer' }}
                        onClick={() => navigateToPreservative(pres.ins_code)}
                      >
                        <div>
                          <strong style={{ color: 'var(--color-accent)' }}>{pres.ins_code}</strong>
                          <span style={{ margin: '0 0.5rem', color: 'var(--text-muted)' }}>|</span>
                          <span>{pres.name}</span>
                        </div>
                        <span className={`risk-badge ${getTierClass(pres.overall_risk_tier)}`}>
                          {pres.overall_risk_tier}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Healthier Alternatives Section */}
            {productDetail.suggested_alternatives && productDetail.suggested_alternatives.length > 0 && (
              <div className="card" style={{ marginBottom: '2rem' }}>
                <h3 className="detail-section-title" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem' }}>
                  🌱 Healthier Alternatives
                </h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1rem' }}>
                  Based on our preservative analysis, we recommend these alternatives in the same category with lower risk scores:
                </p>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.25rem' }}>
                  {productDetail.suggested_alternatives.map((alt) => (
                    <div 
                      key={alt.id} 
                      className="alternative-card"
                      style={{ 
                        display: 'flex', 
                        justifyContent: 'space-between', 
                        alignItems: 'center', 
                        padding: '1rem', 
                        backgroundColor: 'rgba(255,255,255,0.02)', 
                        borderRadius: 'var(--radius-md)', 
                        border: '1px solid var(--border-color)', 
                        cursor: 'pointer',
                        transition: 'transform 0.2s ease, border-color 0.2s ease'
                      }}
                      onClick={() => {
                        setSelectedProductId(alt.id);
                        setProductDetail(null);
                        setCurrentPage('product-detail');
                      }}
                    >
                      <div>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                          {alt.brand}
                        </span>
                        <h4 style={{ margin: '0.2rem 0', fontSize: '1.1rem', color: 'var(--text-primary)' }}>{alt.name}</h4>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{alt.category}</span>
                      </div>
                      
                      {alt.risk_score && (
                        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.25rem' }}>
                          <div 
                            style={{ 
                              width: '40px', 
                              height: '40px', 
                              borderRadius: '50%', 
                              border: '2px solid var(--border-color)', 
                              display: 'flex', 
                              alignItems: 'center', 
                              justifyContent: 'center', 
                              fontSize: '0.9rem', 
                              fontWeight: 700, 
                              color: (() => {
                                const t = (alt.risk_score.score_tier || '').toLowerCase();
                                if (t.includes('low')) return 'var(--color-low)';
                                if (t.includes('moderate')) return 'var(--color-moderate)';
                                if (t.includes('high')) return 'var(--color-high)';
                                return 'var(--color-avoid)';
                              })()
                            }}
                          >
                            {Math.round(alt.risk_score.score_value)}
                          </div>
                          <span className={`risk-badge ${getTierClass(alt.risk_score.score_tier)}`} style={{ fontSize: '0.65rem', padding: '0.1rem 0.4rem' }}>
                            {alt.risk_score.score_tier}
                          </span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Score Breakdown Section (Expandable) */}
            {productDetail.risk_score && (
              <div className="card" id="breakdown" style={{ marginBottom: '2rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem', marginBottom: '1.5rem' }}>
                  <h3 style={{ fontSize: '1.3rem' }}>📐 Scoring Breakdown & Calculations</h3>
                  <button className="btn btn-secondary" onClick={() => setShowBreakdown(!showBreakdown)}>
                    {showBreakdown ? 'Hide Details' : 'Show Details'}
                  </button>
                </div>

                {showBreakdown ? (
                  <div className="animated-fade-in">
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem', marginBottom: '2rem', padding: '1rem', backgroundColor: 'rgba(255, 255, 255, 0.02)', borderRadius: 'var(--radius-md)' }}>
                      <div>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block' }}>Base Sum Risk</span>
                        <strong style={{ fontSize: '1.3rem' }}>{productDetail.risk_score.scoring_breakdown_json.base_sum_risk || 0.0}</strong>
                      </div>
                      <div>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block' }}>Cocktail Multiplier</span>
                        <strong style={{ fontSize: '1.3rem' }}>
                          {productDetail.risk_score.scoring_breakdown_json.cocktail_multiplier}x
                        </strong>
                      </div>
                      <div>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block' }}>Cocktail Effect Applied</span>
                        <strong style={{ fontSize: '1.3rem', color: productDetail.risk_score.scoring_breakdown_json.cocktail_effect_applied ? 'var(--color-high)' : 'var(--text-secondary)' }}>
                          {productDetail.risk_score.scoring_breakdown_json.cocktail_effect_applied ? 'Yes' : 'No'}
                        </strong>
                      </div>
                      <div>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'block' }}>Algorithm Version</span>
                        <strong>{productDetail.risk_score.scoring_version}</strong>
                      </div>
                    </div>

                    <h4 style={{ marginBottom: '1rem' }}>Toxicity Risk Contribution Factors (per Additive):</h4>
                    {productDetail.risk_score.scoring_breakdown_json.additives_detected.length === 0 ? (
                      <p style={{ color: 'var(--text-muted)', fontStyle: 'italic' }}>No additives detected.</p>
                    ) : (
                      <table className="data-table">
                        <thead>
                          <tr>
                            <th>Additive</th>
                            <th>Regulatory Gap (30%)</th>
                            <th>Lab Toxicity (40%)</th>
                            <th>Literature Severity (30%)</th>
                            <th>Additive Risk Contribution</th>
                          </tr>
                        </thead>
                        <tbody>
                          {productDetail.risk_score.scoring_breakdown_json.additives_detected.map((ad, idx) => (
                            <tr key={idx}>
                              <td>
                                <strong style={{ color: 'var(--color-accent)', cursor: 'pointer' }} onClick={() => navigateToPreservative(ad.ins_code)}>
                                  {ad.ins_code}
                                </strong>
                                <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{ad.name}</div>
                              </td>
                              <td>{ad.gap_factor} / 1.0</td>
                              <td>{ad.lab_factor} / 1.0</td>
                              <td>{ad.lit_factor} / 1.0</td>
                              <td>
                                <strong style={{ fontSize: '1rem' }}>{ad.base_risk} / 10</strong>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    )}
                    
                    <div style={{ marginTop: '1.5rem', padding: '1rem', backgroundColor: 'rgba(255,255,255,0.03)', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--color-accent)', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      <strong>Formula Context:</strong> Score = min(100, Base Sum Risk × Cocktail Multiplier × 10). When 2+ flagged additives are present, a 1.25x cocktail multiplier is applied reflecting additive cumulative effects.
                    </div>
                  </div>
                ) : (
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', textAlign: 'center', padding: '1.5rem', cursor: 'pointer' }} onClick={() => setShowBreakdown(true)}>
                    Click "Show Details" to view calculations, factors, and cocktail effect multipliers.
                  </p>
                )}
              </div>
            )}
          </div>
        )}

        {!loading && currentPage === 'compare' && (
          <div className="animated-fade-in">
            <div style={{ marginBottom: '2.5rem', textAlign: 'center' }}>
              <h1 style={{ fontSize: '2.5rem', marginBottom: '0.75rem', fontWeight: 800 }}>Product Comparison</h1>
              <p style={{ color: 'var(--text-secondary)', maxWidth: '600px', margin: '0 auto' }}>
                Compare additive risk profiles, regulatory gaps, and total harm scores of up to 3 products side-by-side to make safer food choices.
              </p>
            </div>

            {compareBucket.length === 0 ? (
              <div className="card" style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-secondary)' }}>
                <h3>No products selected for comparison.</h3>
                <p style={{ marginTop: '0.5rem', marginBottom: '1.5rem' }}>Browse the products index and click "Compare" on items to add them here.</p>
                <button className="btn btn-primary" onClick={() => setCurrentPage('products')}>Go Search Products</button>
              </div>
            ) : (
              <div>
                <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '1rem' }}>
                  <button className="btn btn-secondary" onClick={() => setCompareBucket([])}>Clear Comparison Bucket</button>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: `repeat(${compareBucket.length}, 1fr)`, gap: '1.5rem' }}>
                  {compareBucket.map((prod) => (
                    <div key={prod.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                      <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem', position: 'relative' }}>
                        <button 
                          style={{ position: 'absolute', top: 0, right: 0, background: 'none', border: 'none', color: 'var(--color-severe)', fontSize: '1.2rem', cursor: 'pointer' }}
                          onClick={() => toggleCompare(prod)}
                          title="Remove from comparison"
                        >
                          &times;
                        </button>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{prod.brand}</span>
                        <h2 style={{ fontSize: '1.4rem', marginTop: '0.25rem', color: 'var(--text-primary)' }}>{prod.name}</h2>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Barcode: {prod.barcode}</span>
                      </div>

                      {prod.risk_score && (
                        <div style={{ textAlign: 'center', padding: '1rem', backgroundColor: 'rgba(255,255,255,0.02)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
                          <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.5rem' }}>HARM SCORE</span>
                          <div style={{ fontSize: '2.5rem', fontWeight: 800, color: (() => { const t = (prod.risk_score.score_tier||'').toLowerCase(); if(t.includes('low')) return 'var(--color-low)'; if(t.includes('moderate')) return 'var(--color-moderate)'; if(t.includes('high')) return 'var(--color-high)'; return 'var(--color-avoid)'; })() }}>
                            {Math.round(prod.risk_score.score_value)}
                          </div>
                          <span className={`risk-badge ${getTierClass(prod.risk_score.score_tier)}`} style={{ marginTop: '0.5rem' }}>
                            {prod.risk_score.score_tier}
                          </span>
                        </div>
                      )}

                      <div>
                        <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.25rem', marginBottom: '0.75rem' }}>
                          Detected Preservatives / Additives
                        </h4>
                        {prod.preservatives && prod.preservatives.length === 0 ? (
                          <span style={{ color: 'var(--color-low)', fontSize: '0.85rem', fontWeight: 600 }}>None Flagged</span>
                        ) : (
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                            {prod.preservatives.map((pr) => (
                              <div 
                                key={pr.id} 
                                style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', padding: '0.4rem 0.6rem', backgroundColor: 'rgba(255,255,255,0.03)', borderRadius: '4px', cursor: 'pointer' }}
                                onClick={() => navigateToPreservative(pr.ins_code)}
                              >
                                <span><strong>{pr.ins_code}</strong> ({pr.name})</span>
                                <span style={{ color: `var(--color-${pr.overall_risk_tier.toLowerCase()})`, fontWeight: 700 }}>{pr.overall_risk_tier}</span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>

                      <div>
                        <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.25rem', marginBottom: '0.5rem' }}>
                          Ingredients Raw Text
                        </h4>
                        <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5, maxHeight: '150px', overflowY: 'auto', padding: '0.5rem', backgroundColor: 'rgba(255,255,255,0.01)', borderRadius: '4px' }}>
                          {prod.ingredients_raw_text}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {!loading && currentPage === 'preservatives' && (
          <div className="animated-fade-in">
            <div style={{ marginBottom: '2.5rem', textAlign: 'center' }}>
              <h1 style={{ fontSize: '2.5rem', marginBottom: '0.75rem', fontWeight: 800 }}>Food Additive Directory</h1>
              <p style={{ color: 'var(--text-secondary)', maxWidth: '600px', margin: '0 auto' }}>
                Browse FSSAI-regulated preservatives, artificial colors, and sweeteners mapped against international toxicity benchmarks.
              </p>
            </div>

            <div className="grid-3">
              {preservatives.map((p) => (
                <div key={p.id} className="card" onClick={() => navigateToPreservative(p.ins_code)} style={{ cursor: 'pointer' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                    <span style={{ fontFamily: 'var(--font-title)', fontWeight: 700, color: 'var(--color-accent)', fontSize: '0.9rem' }}>
                      {p.ins_code}
                    </span>
                    <span className={`risk-badge risk-${p.overall_risk_tier}`}>
                      {p.overall_risk_tier}
                    </span>
                  </div>
                  <h3 style={{ fontSize: '1.2rem', marginBottom: '0.5rem' }}>{p.name}</h3>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginBottom: '1rem' }}>
                    {p.category}
                  </p>
                  <span style={{ fontSize: '0.8rem', color: 'var(--color-accent)', fontWeight: 600 }}>
                    View Toxicological Data &rarr;
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {!loading && currentPage === 'detail' && detail && (
          <div className="animated-fade-in">
            <button 
              className="btn btn-secondary" 
              onClick={() => { setCurrentPage('preservatives'); setSelectedId(null); }}
              style={{ marginBottom: '2rem' }}
            >
              &larr; Back to Directory
            </button>

            <div className="card" style={{ marginBottom: '2rem' }}>
              <div className="preservative-header">
                <div>
                  <span style={{ color: 'var(--color-accent)', fontWeight: 700, fontSize: '1rem', fontFamily: 'var(--font-title)' }}>
                    {detail.ins_code}
                  </span>
                  <h1 style={{ fontSize: '2.2rem', marginTop: '0.25rem' }}>{detail.name}</h1>
                  <p className="preservative-meta">
                    <strong>Category:</strong> {detail.category} | <strong>Aliases:</strong> {detail.common_names.join(', ')}
                  </p>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '0.25rem' }}>
                    OVERALL RISK TIER
                  </span>
                  <span className={`risk-badge risk-${detail.overall_risk_tier}`} style={{ fontSize: '1rem', padding: '0.5rem 1rem' }}>
                    {detail.overall_risk_tier}
                  </span>
                </div>
              </div>

              {/* FSSAI vs WHO/EFSA Gap Visualizer */}
              <div style={{ marginTop: '2rem' }}>
                <h3 className="detail-section-title">Regulatory Comparison Benchmarks</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '1.5rem' }}>
                  A comparison of maximum permitted limits set by the Food Safety and Standards Authority of India (FSSAI) versus international Acceptable Daily Intake (ADI) safety benchmarks established by WHO/JECFA and EFSA.
                </p>

                <div className="comparison-container">
                  {/* FSSAI Limit Bar */}
                  <div className="comparison-bar-row">
                    <div className="comparison-label">
                      <span>FSSAI Max Permitted Limit ({detail.fssai_food_category})</span>
                      <span style={{ fontWeight: 700 }}>
                        {detail.fssai_permitted_limit ? `${detail.fssai_permitted_limit} ${detail.fssai_limit_unit}` : 'Not Limited / GMP'}
                      </span>
                    </div>
                    <div className="comparison-bar-bg">
                      <div 
                        className="comparison-bar-fill" 
                        style={{ 
                          width: detail.fssai_permitted_limit ? `${Math.min(100, (detail.fssai_permitted_limit / 1000) * 100)}%` : '100%',
                          backgroundColor: 'var(--color-accent)'
                        }}
                      ></div>
                    </div>
                  </div>

                  {/* WHO ADI Bar */}
                  <div className="comparison-bar-row">
                    <div className="comparison-label">
                      <span>WHO / JECFA Acceptable Daily Intake (ADI)</span>
                      <span style={{ fontWeight: 700 }}>
                        {detail.who_adi_value !== 999.00 ? `${detail.who_adi_value} ${detail.who_adi_unit}` : 'Not Specified'}
                      </span>
                    </div>
                    <div className="comparison-bar-bg">
                      <div 
                        className="comparison-bar-fill" 
                        style={{ 
                          width: detail.who_adi_value && detail.who_adi_value !== 999.00 ? `${Math.min(100, (detail.who_adi_value / 40) * 100)}%` : '100%',
                          backgroundColor: 'var(--color-low)'
                        }}
                      ></div>
                    </div>
                  </div>

                  {/* EFSA ADI Bar */}
                  <div className="comparison-bar-row">
                    <div className="comparison-label">
                      <span>EFSA Acceptable Daily Intake (ADI)</span>
                      <span style={{ fontWeight: 700 }}>
                        {detail.efsa_adi_value !== 999.00 ? `${detail.efsa_adi_value} mg/kg bw` : 'Not Specified / Withdrawn'}
                      </span>
                    </div>
                    <div className="comparison-bar-bg">
                      <div 
                        className="comparison-bar-fill" 
                        style={{ 
                          width: detail.efsa_adi_value && detail.efsa_adi_value !== 999.00 ? `${Math.min(100, (detail.efsa_adi_value / 40) * 100)}%` : '10%',
                          backgroundColor: detail.efsa_adi_value === 0 ? 'var(--color-severe)' : 'var(--color-moderate)'
                        }}
                      ></div>
                    </div>
                  </div>
                </div>

                {detail.efsa_notes && (
                  <div style={{ backgroundColor: 'rgba(255, 255, 255, 0.03)', padding: '1rem', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--color-moderate)', fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: '1.5rem' }}>
                    <strong style={{ display: 'block', marginBottom: '0.5rem' }}>EFSA Toxicological Review Notes:</strong>
                    <div>{renderMarkdown(detail.efsa_notes)}</div>
                  </div>
                )}
              </div>
            </div>

            {/* Lab Toxicity Data & Literature Evidence grid */}
            <div className="grid-2" style={{ marginBottom: '2rem' }}>
              {/* Lab Results */}
              <div className="card">
                <div style={{ display: 'flex', justifycontent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                  <h3 className="detail-section-title" style={{ margin: 0 }}>Proprietary Lab Assays</h3>
                  <span className="demo-badge">In-House Data</span>
                </div>
                {detail.lab_results.length === 0 ? (
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', fontStyle: 'italic' }}>
                    No lab toxicity results registered for this compound in the current phase.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                    {detail.lab_results.map((lr) => (
                      <div key={lr.id} style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600, fontSize: '0.95rem', marginBottom: '0.25rem' }}>
                          <span>{lr.assay_type}</span>
                          <span style={{ color: 'var(--color-accent)' }}>{lr.result_value} {lr.unit}</span>
                        </div>
                        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                          {renderMarkdown(lr.interpretation_text)}
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
                          <span>Test Concentration: {lr.concentration} ug/mL</span>
                          <span>Ref: {lr.raw_data_ref}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Literature Evidence */}
              <div className="card">
                <h3 className="detail-section-title">Peer-Reviewed Literature</h3>
                {detail.literature_evidence.length === 0 ? (
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', fontStyle: 'italic' }}>
                    No qualitative literature entries registered for this compound in the current phase.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                    {detail.literature_evidence.map((lit) => (
                      <div key={lit.id} style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem' }}>
                        <div style={{ fontSize: '0.95rem', marginBottom: '0.5rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                          {renderMarkdown(lit.finding_summary)}
                        </div>
                        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontStyle: 'italic', marginBottom: '0.5rem' }}>
                          {lit.citation_text}
                        </p>
                        {lit.source_url && (
                          <a href={lit.source_url} target="_blank" rel="noopener noreferrer" style={{ fontSize: '0.75rem', fontWeight: 600 }}>
                            View Source Publication &rarr;
                          </a>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {!loading && currentPage === 'chat' && (
          <div className="animated-fade-in" style={{ display: 'grid', gridTemplateColumns: '3fr 1fr', gap: '2rem' }}>
            {/* Left Column: Chat Window */}
            <div className="card" style={{ display: 'flex', flexDirection: 'column', height: '650px', padding: '1.5rem' }}>
              <div style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem', marginBottom: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <h2 style={{ fontSize: '1.4rem', color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span>🤖</span> ScanSafe AI Chatbot
                  </h2>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.8rem' }}>
                    Ask about food safety, toxic additives, FSSAI regulations, or get alternatives.
                  </p>
                </div>
                {selectedChatProduct && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', backgroundColor: 'rgba(99, 102, 241, 0.1)', padding: '0.4rem 0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid rgba(99, 102, 241, 0.2)' }}>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-primary)' }}>
                      Context: <strong>{selectedChatProduct.name}</strong>
                    </span>
                    <button 
                      style={{ background: 'none', border: 'none', color: 'var(--color-severe)', cursor: 'pointer', fontSize: '1.2rem', padding: 0 }}
                      onClick={() => setSelectedChatProduct(null)}
                      title="Clear product context"
                    >
                      &times;
                    </button>
                  </div>
                )}
              </div>

              {/* Chat Message Scrollable Container */}
              <div style={{ flex: 1, overflowY: 'auto', paddingRight: '0.5rem', marginBottom: '1rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {chatMessages.map((msg, idx) => (
                  <div key={idx} style={{ display: 'flex', flexDirection: 'column', alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start' }}>
                    <div style={{ display: 'flex', gap: '0.5rem', maxWidth: '85%', flexDirection: msg.role === 'user' ? 'row-reverse' : 'row' }}>
                      {/* Avatar */}
                      <div style={{ 
                        width: '32px', 
                        height: '32px', 
                        borderRadius: '50%', 
                        display: 'flex', 
                        alignItems: 'center', 
                        justifyContent: 'center', 
                        fontSize: '0.9rem',
                        flexShrink: 0,
                        backgroundColor: msg.role === 'user' ? 'var(--color-accent)' : 'rgba(255,255,255,0.1)',
                        border: '1px solid var(--border-color)'
                      }}>
                        {msg.role === 'user' ? '👤' : '🛡️'}
                      </div>
                      
                      {/* Bubble */}
                      <div className={`chat-bubble ${msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-agent'}`} style={{ maxWidth: '100%' }}>
                        {msg.role === 'user' ? (
                          <p>{msg.content}</p>
                        ) : (
                          <div>
                            {renderMarkdown(msg.content)}
                            
                            {/* Render matching product card if available in context */}
                            {msg.context && msg.context.matched_products && msg.context.matched_products.length > 0 && (
                              <div style={{ marginTop: '1rem', borderTop: '1px solid var(--border-color)', paddingTop: '0.75rem' }}>
                                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '0.5rem' }}>
                                  ANALYZED PRODUCT DETECTED:
                                </span>
                                {msg.context.matched_products.map((prod) => (
                                  <div 
                                    key={prod.id} 
                                    style={{ 
                                      backgroundColor: 'rgba(255,255,255,0.03)', 
                                      padding: '0.6rem 0.8rem', 
                                      borderRadius: 'var(--radius-sm)', 
                                      border: '1px solid var(--border-color)', 
                                      display: 'flex', 
                                      justifyContent: 'space-between', 
                                      alignItems: 'center',
                                      cursor: 'pointer'
                                    }}
                                    onClick={() => { setSelectedProductId(prod.id); setProductDetail(null); setCurrentPage('product-detail'); }}
                                  >
                                    <div>
                                      <strong style={{ color: 'var(--text-primary)', fontSize: '0.85rem' }}>{prod.brand} - {prod.name}</strong>
                                      <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Category: {prod.category}</div>
                                    </div>
                                    <span className={`risk-badge ${getTierClass(prod.score_tier)}`} style={{ fontSize: '0.7rem', padding: '0.2rem 0.5rem' }}>
                                      Score: {prod.score_value}
                                    </span>
                                  </div>
                                ))}
                              </div>
                            )}

                            {/* Render alternative cards if returned by backend */}
                            {msg.context && msg.context.suggested_alternatives && msg.context.suggested_alternatives.length > 0 && (
                              <div style={{ marginTop: '1rem', borderTop: '1px solid var(--border-color)', paddingTop: '0.75rem' }}>
                                <span style={{ fontSize: '0.75rem', color: 'var(--color-low)', fontWeight: 600, display: 'block', marginBottom: '0.5rem' }}>
                                  💡 SUGGESTED HEALTHIER ALTERNATIVES:
                                </span>
                                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                                  {msg.context.suggested_alternatives.map((alt) => (
                                    <div 
                                      key={alt.id} 
                                      style={{ 
                                        backgroundColor: 'rgba(16, 185, 129, 0.04)', 
                                        padding: '0.6rem 0.8rem', 
                                        borderRadius: 'var(--radius-sm)', 
                                        border: '1px solid rgba(16, 185, 129, 0.15)', 
                                        display: 'flex', 
                                        justifyContent: 'space-between', 
                                        alignItems: 'center',
                                        cursor: 'pointer'
                                      }}
                                      onClick={() => { setSelectedProductId(alt.id); setProductDetail(null); setCurrentPage('product-detail'); }}
                                    >
                                      <div>
                                        <strong style={{ color: 'var(--text-primary)', fontSize: '0.85rem' }}>{alt.brand} - {alt.name}</strong>
                                        <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Category: {alt.category}</div>
                                      </div>
                                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                        <span className={`risk-badge ${getTierClass(alt.score_tier)}`} style={{ fontSize: '0.7rem', padding: '0.2rem 0.5rem' }}>
                                          Score: {alt.score_value}
                                        </span>
                                        <span style={{ fontSize: '0.8rem', color: 'var(--color-low)' }}>View Details &rarr;</span>
                                      </div>
                                    </div>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
                
                {chatLoading && (
                  <div style={{ display: 'flex', gap: '0.5rem', alignSelf: 'flex-start' }}>
                    <div style={{ 
                      width: '32px', 
                      height: '32px', 
                      borderRadius: '50%', 
                      display: 'flex', 
                      alignItems: 'center', 
                      justifyContent: 'center', 
                      fontSize: '0.9rem',
                      backgroundColor: 'rgba(255,255,255,0.1)',
                      border: '1px solid var(--border-color)'
                    }}>
                      🛡️
                    </div>
                    <div className="chat-bubble chat-bubble-agent" style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.85rem 1.2rem' }}>
                      <span style={{ color: 'var(--text-secondary)' }}>ScanSafe AI is thinking</span>
                      <div style={{ display: 'flex', gap: '0.2rem' }}>
                        <div style={{ width: '6px', height: '6px', backgroundColor: 'var(--text-secondary)', borderRadius: '50%', animation: 'bounce 1.4s infinite ease-in-out both' }}></div>
                        <div style={{ width: '6px', height: '6px', backgroundColor: 'var(--text-secondary)', borderRadius: '50%', animation: 'bounce 1.4s infinite ease-in-out both 0.2s' }}></div>
                        <div style={{ width: '6px', height: '6px', backgroundColor: 'var(--text-secondary)', borderRadius: '50%', animation: 'bounce 1.4s infinite ease-in-out both 0.4s' }}></div>
                      </div>
                    </div>
                  </div>
                )}
              </div>

              {/* Chat Input Form */}
              <form onSubmit={handleSendChatMessage} style={{ display: 'flex', gap: '0.75rem', borderTop: '1px solid var(--border-color)', paddingTop: '1rem' }}>
                <input 
                  type="text" 
                  placeholder={chatLoading ? "AI is typing..." : "Type your safety query here... (e.g. Is sodium benzoate safe?)"}
                  className="input-field"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  disabled={chatLoading}
                />
                <button className="btn btn-primary" type="submit" disabled={chatLoading || !chatInput.trim()}>
                  Send
                </button>
              </form>
            </div>

            {/* Right Column: Information Panel & Suggestion Chips */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              {/* Context Information Card */}
              <div className="card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span>💡</span> How to use AI Chat
                </h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', lineHeight: 1.5, marginBottom: '0.75rem' }}>
                  The chatbot retrieves regulatory details, lab assay figures, and literature evidence for additives mentioned in your query.
                </p>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', lineHeight: 1.5 }}>
                  When looking at products, it queries alternatives in the same category with lower harm scores automatically!
                </p>
              </div>

              {/* Quick Query suggestions */}
              <div className="card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '0.75rem' }}>🎯 Quick Suggestions</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  {[
                    "Is Sodium Benzoate safe?",
                    "What is MSG (INS 621)?",
                    "Tell me about Masala Munch safety",
                    "Suggest a healthy snack alternative"
                  ].map((q, idx) => (
                    <button 
                      key={idx}
                      className="btn btn-secondary"
                      style={{ padding: '0.5rem 1rem', fontSize: '0.85rem', justifyContent: 'flex-start', textAlign: 'left' }}
                      onClick={() => {
                        setChatInput(q);
                      }}
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {!loading && currentPage === 'about' && (
          <div className="animated-fade-in card" style={{ maxWidth: '800px', margin: '0 auto' }}>
            <h1 style={{ fontSize: '2rem', marginBottom: '1.5rem' }}>Methodology & Disclosures</h1>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', fontSize: '0.95rem', lineHeight: 1.6, color: 'var(--text-secondary)' }}>
              <section>
                <h3 style={{ color: 'var(--text-primary)', marginBottom: '0.5rem' }}>1. Data Integrity and Sources</h3>
                <p>
                  ScanSafe aggregates safety limits from the <strong>Food Safety and Standards Authority of India (FSSAI) Compendium of Food Additives Regulations</strong> and matches them against international daily intake standards defined by the <strong>World Health Organization (WHO/JECFA)</strong> and the <strong>European Food Safety Authority (EFSA)</strong>.
                </p>
              </section>

              <section>
                <h3 style={{ color: 'var(--text-primary)', marginBottom: '0.5rem' }}>2. Laboratory Toxicity Assays</h3>
                <p>
                  To verify regulatory guidelines experimentally, our laboratories perform acute toxicity screening using key model systems:
                </p>
                <ul style={{ paddingLeft: '1.5rem', marginTop: '0.5rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <li><strong>Brine Shrimp (Artemia salina) Lethality Assay:</strong> Measures acute mortality rates (LC50) indicating baseline environmental/biological toxicity.</li>
                  <li><strong>Red Blood Cell (RBC) Hemolysis Assay:</strong> Evaluates membrane destabilization and cellular rupture risks on erythrocytes.</li>
                  <li><strong>Seed Germination Inhibition:</strong> Gauges phytotoxic effects and developmental stunting on Vigna radiata seeds.</li>
                </ul>
              </section>

              <section style={{ backgroundColor: 'rgba(239, 68, 68, 0.08)', border: '1px solid rgba(239, 68, 68, 0.2)', padding: '1.5rem', borderRadius: 'var(--radius-md)' }}>
                <h3 style={{ color: 'var(--color-severe)', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  ⚠️ Legal Disclaimer & Medical Disclosure
                </h3>
                <p style={{ color: 'var(--text-primary)' }}>
                  <strong>This platform is a regulatory and toxicological transparency tool. It is NOT medical advice.</strong> The calculated harm scores and laboratory toxicity statistics represent comparative research findings and regulatory gaps. They do not constitute a medical diagnosis, dietary prescription, or a guarantee of product safety or danger. Always consult a qualified healthcare professional regarding personal dietary requirements and medical conditions.
                </p>
              </section>
            </div>
          </div>
        )}
      </main>

      <footer className="footer">
        <div style={{ maxWidth: 'var(--max-width)', margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
          <span>&copy; {new Date().getFullYear()} ScanSafe India. All rights reserved.</span>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <span style={{ textDecoration: 'underline', cursor: 'pointer' }} onClick={() => setCurrentPage('about')}>Disclosures</span>
            <span>|</span>
            <span>Regulatory Transparency Index</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
