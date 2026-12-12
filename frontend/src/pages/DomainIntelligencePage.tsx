
import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  Globe,
  Search,
  ShieldCheck,
  ShieldAlert,
  Lock,
  Unlock,
  Network,
  Fingerprint,
  AlertTriangle,
} from 'lucide-react'

function DomainIntelligencePage() {
  const [url, setUrl] = useState('')
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const analyzeDomain = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setResult(null)

    if (!url.trim()) {
      setError('Please enter a URL.')
      return
    }

    setLoading(true)

    try {
      const response = await fetch('http://127.0.0.1:8000/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url.trim() }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Analysis failed.')
      }

      const normalized = url.match(/^https?:\/\//i)
        ? url.trim()
        : `http://${url.trim()}`

      const parsed = new URL(normalized)
      const hostname = parsed.hostname
      const labels = hostname.split('.').filter(Boolean)
      const isIP = /^\d{1,3}(\.\d{1,3}){3}$/.test(hostname)
      const suspiciousWords = [
        'login', 'verify', 'account', 'secure',
        'update', 'banking', 'signin', 'password',
        'wallet', 'payment', 'support',
      ].filter(word => normalized.toLowerCase().includes(word))

      setResult({
        ...data,
        domain: hostname,
        protocol: parsed.protocol.replace(':', '').toUpperCase(),
        isHttps: parsed.protocol === 'https:',
        isIP,
        subdomains: Math.max(0, labels.length - 2),
        path: parsed.pathname,
        suspiciousWords,
      })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to analyze URL.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="threat-page">
      <div className="page-heading">
        <div>
          <span className="section-eyebrow">DOMAIN SECURITY</span>
          <h1>Domain Intelligence</h1>
          <p>Inspect URL structure and evaluate its phishing risk.</p>
        </div>
        <div className="threat-live-label">
          <Fingerprint size={15} />
          INTELLIGENCE ENGINE
        </div>
      </div>

      <motion.section
        className="threat-panel"
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="threat-panel-heading">
          <div>
            <h3>Domain Analyzer</h3>
            <p>Enter a URL for ML-powered security analysis.</p>
          </div>
          <Globe />
        </div>

        <form onSubmit={analyzeDomain}>
          <div className="history-search">
            <Search size={17} />
            <input
              value={url}
              onChange={e => setUrl(e.target.value)}
              placeholder="https://example.com"
            />
          </div>

          <button
            type="submit"
            className="domain-analyze-button"
            disabled={loading}
          >
            {loading ? 'Analyzing...' : 'Analyze Domain'}
          </button>
        </form>

        {error && <p className="domain-error">{error}</p>}
      </motion.section>

      {result && (
        <motion.div
          className="domain-results"
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <section className="threat-panel domain-main-result">
            <div className="threat-panel-heading">
              <div>
                <h3>Analysis Result</h3>
                <p>{result.domain}</p>
              </div>
              {result.is_phishing
                ? <ShieldAlert color="#fb7185" size={27} />
                : <ShieldCheck color="#34d399" size={27} />}
            </div>

            <div className="domain-risk-result">
              <span>ML PHISHING RISK SCORE</span>
              <strong>{Number(result.risk_score).toFixed(2)}%</strong>
              <span className={`history-status ${result.is_phishing ? 'threat' : 'safe'}`}>
                {result.prediction}
              </span>
            </div>

            <p className="domain-message">{result.message}</p>
          </section>

          <section className="threat-panel">
            <div className="threat-panel-heading">
              <div>
                <h3>Domain Properties</h3>
                <p>Features extracted from the submitted URL</p>
              </div>
              <Network />
            </div>

            <div className="domain-property-grid">
              <div>
                {result.isHttps ? <Lock /> : <Unlock />}
                <span>HTTPS Protocol</span>
                <strong>{result.isHttps ? 'Enabled' : 'Not detected'}</strong>
              </div>

              <div>
                <Globe />
                <span>Protocol</span>
                <strong>{result.protocol}</strong>
              </div>

              <div>
                <Network />
                <span>Subdomains</span>
                <strong>{result.subdomains}</strong>
              </div>

              <div>
                <Fingerprint />
                <span>IP Address Host</span>
                <strong>{result.isIP ? 'Yes' : 'No'}</strong>
              </div>
            </div>
          </section>

          <section className="threat-panel">
            <div className="threat-panel-heading">
              <div>
                <h3>URL Structure Inspection</h3>
                <p>Additional structural observations</p>
              </div>
              <AlertTriangle />
            </div>

            <div className="domain-detail-row">
              <span>Hostname</span>
              <strong>{result.domain}</strong>
            </div>

            <div className="domain-detail-row">
              <span>Path</span>
              <strong>{result.path || '/'}</strong>
            </div>

            <div className="domain-detail-row">
              <span>Suspicious keyword matches</span>
              <strong>
                {result.suspiciousWords.length
                  ? result.suspiciousWords.join(', ')
                  : 'None detected'}
              </strong>
            </div>
          </section>

          <div className="threat-note">
            <AlertTriangle size={17} />
            <p>
              HTTPS alone does not prove a website is safe. This tool
              analyzes URL features and does not visit or verify the
              submitted website.
            </p>
          </div>
        </motion.div>
      )}
    </div>
  )
}

export default DomainIntelligencePage
