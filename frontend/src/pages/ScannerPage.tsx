
import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  ScanSearch,
  ShieldCheck,
  AlertTriangle,
  LoaderCircle,
  LockKeyhole,
  Globe,
  Activity,
  Search,
} from 'lucide-react'

interface ScanResult {
  url: string
  prediction: string
  is_phishing: boolean
  phishing_probability: number
  risk_score: number
  risk_level: string
  message: string
  disclaimer: string
}

export default function ScannerPage() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<ScanResult | null>(null)

  const handleScan = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()

    if (!url.trim()) {
      setError('Please enter a URL to scan.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch('http://127.0.0.1:8000/scan', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ url: url.trim() }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to scan this URL.')
      }

      setResult(data)

      const previousScans = JSON.parse(
        localStorage.getItem('phishguard_scans') || '[]'
      )

      localStorage.setItem(
        'phishguard_scans',
        JSON.stringify([
          { ...data, scanned_at: new Date().toISOString() },
          ...previousScans,
        ])
      )
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Could not connect to the detection server.'
      )
    } finally {
      setLoading(false)
    }
  }

  const riskColor =
    result?.risk_level === 'High'
      ? 'red'
      : result?.risk_level === 'Medium'
        ? 'amber'
        : 'green'

  return (
    <div className="scanner-page">
      <motion.div
        className="scanner-heading"
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="overview-eyebrow">
          <Activity size={14} /> AI THREAT DETECTION
        </div>

        <h1>URL Security Scanner</h1>

        <p>
          Analyze suspicious URLs with our machine learning detection engine.
        </p>
      </motion.div>

      <motion.div
        className="scanner-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.15 }}
      >
        <div className="scanner-card-title">
          <div className="scanner-title-icon">
            <ScanSearch size={22} />
          </div>

          <div>
            <h2>Analyze a Website</h2>
            <p>Enter a URL to check its phishing risk.</p>
          </div>
        </div>

        <form onSubmit={handleScan}>
          <label htmlFor="url-input">Website URL</label>

          <div className="scanner-input-wrap">
            <Globe size={19} />

            <input
              id="url-input"
              type="text"
              placeholder="https://example.com"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
            />

            <button type="submit" disabled={loading}>
              {loading ? (
                <LoaderCircle className="spin-icon" size={17} />
              ) : (
                <Search size={17} />
              )}

              {loading ? 'Scanning...' : 'Scan URL'}
            </button>
          </div>
        </form>

        <div className="scanner-security-note">
          <LockKeyhole size={14} />
          URLs are analyzed by extracting features. The scanner does not open
          the submitted website.
        </div>
      </motion.div>

      {loading && (
        <motion.div
          className="scan-loading-panel"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <div className="scan-radar">
            <div className="radar-ring ring-one" />
            <div className="radar-ring ring-two" />
            <div className="radar-ring ring-three" />
            <div className="radar-sweep" />
            <ScanSearch size={30} />
          </div>

          <h3>Analyzing URL...</h3>
          <p>Extracting features and evaluating potential threats.</p>
        </motion.div>
      )}

      {error && (
        <div className="scanner-error">
          <AlertTriangle size={18} />
          <span>{error}</span>
        </div>
      )}

      {result && (
        <motion.div
          className={`scan-result-card ${riskColor}`}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="result-header">
            <div>
              <div className="overview-eyebrow">SCAN RESULT</div>
              <h2>Security Analysis</h2>
            </div>

            {result.is_phishing ? (
              <AlertTriangle size={30} />
            ) : (
              <ShieldCheck size={30} />
            )}
          </div>

          <div className="result-url">
            <Globe size={16} />
            <span>{result.url}</span>
          </div>

          <div className="result-main">
            <div>
              <span className="result-label">MODEL PREDICTION</span>
              <h3>{result.prediction}</h3>
            </div>

            <div className="risk-score">
              <span className="result-label">PHISHING RISK</span>
              <strong>{result.risk_score}%</strong>
            </div>
          </div>

          <div className="risk-progress">
            <div
              className="risk-progress-fill"
              style={{ width: `${Math.min(100, Math.max(0, result.risk_score))}%` }}
            />
          </div>

          <div className="result-risk-level">
            Risk Level: <strong>{result.risk_level}</strong>
          </div>

          <p className="result-message">{result.message}</p>

          <div className="result-disclaimer">
            <LockKeyhole size={15} />
            {result.disclaimer}
          </div>
        </motion.div>
      )}

      <div className="scanner-info-grid">
        <div className="scanner-info-card">
          <ShieldCheck size={21} />
          <h3>ML Detection</h3>
          <p>Machine learning-based URL classification.</p>
        </div>

        <div className="scanner-info-card">
          <Activity size={21} />
          <h3>Risk Assessment</h3>
          <p>Phishing probability and risk categorization.</p>
        </div>

        <div className="scanner-info-card">
          <LockKeyhole size={21} />
          <h3>Safe Analysis</h3>
          <p>Analyzes URL features without visiting the website.</p>
        </div>
      </div>
    </div>
  )
}
