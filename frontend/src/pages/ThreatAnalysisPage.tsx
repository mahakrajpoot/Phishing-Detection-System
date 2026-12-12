
import { useEffect, useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import {
  ShieldAlert,
  ShieldCheck,
  Activity,
  AlertTriangle,
  Radar,
  TrendingUp,
} from 'lucide-react'

type ScanRecord = {
  url: string
  prediction: string
  is_phishing: boolean
  risk_score: number
  risk_level: string
  scanned_at: string
}

function ThreatAnalysisPage() {
  const [scans, setScans] = useState<ScanRecord[]>([])

  useEffect(() => {
    try {
      const saved = JSON.parse(
        localStorage.getItem('phishguard_scans') || '[]'
      )
      setScans(Array.isArray(saved) ? saved : [])
    } catch {
      setScans([])
    }
  }, [])

  const analysis = useMemo(() => {
    const phishing = scans.filter(scan => scan.is_phishing).length
    const legitimate = scans.length - phishing
    const high = scans.filter(scan => scan.risk_level === 'High').length
    const medium = scans.filter(scan => scan.risk_level === 'Medium').length
    const low = scans.filter(scan => scan.risk_level === 'Low').length

    return {
      total: scans.length,
      phishing,
      legitimate,
      high,
      medium,
      low,
      phishingPercent: scans.length
        ? (phishing / scans.length) * 100
        : 0,
      legitimatePercent: scans.length
        ? (legitimate / scans.length) * 100
        : 0,
    }
  }, [scans])

  return (
    <div className="threat-page">
      <div className="page-heading">
        <div>
          <span className="section-eyebrow">SECURITY INTELLIGENCE</span>
          <h1>Threat Analysis</h1>
          <p>Understand threats detected by your URL scanning activity.</p>
        </div>
        <div className="threat-live-label">
          <Activity size={15} />
          LOCAL SCAN ANALYTICS
        </div>
      </div>

      <div className="threat-stats-grid">
        <motion.div className="threat-stat-card" whileHover={{ y: -4 }}>
          <Activity />
          <span>Total Scans</span>
          <strong>{analysis.total}</strong>
        </motion.div>

        <motion.div className="threat-stat-card danger" whileHover={{ y: -4 }}>
          <ShieldAlert />
          <span>Phishing Detected</span>
          <strong>{analysis.phishing}</strong>
        </motion.div>

        <motion.div className="threat-stat-card success" whileHover={{ y: -4 }}>
          <ShieldCheck />
          <span>Legitimate URLs</span>
          <strong>{analysis.legitimate}</strong>
        </motion.div>

        <motion.div className="threat-stat-card warning" whileHover={{ y: -4 }}>
          <AlertTriangle />
          <span>High Risk Scans</span>
          <strong>{analysis.high}</strong>
        </motion.div>
      </div>

      <div className="threat-analysis-grid">
        <section className="threat-panel">
          <div className="threat-panel-heading">
            <div>
              <h3>Detection Distribution</h3>
              <p>Based on your saved scan history</p>
            </div>
            <Radar />
          </div>

          {analysis.total === 0 ? (
            <div className="threat-empty">
              <Radar size={35} />
              <h3>No scan data available</h3>
              <p>Scan some URLs to generate threat analysis.</p>
            </div>
          ) : (
            <>
              <div className="threat-bar-label">
                <span>Phishing</span>
                <strong>{analysis.phishing} ({analysis.phishingPercent.toFixed(1)}%)</strong>
              </div>
              <div className="threat-progress">
                <div
                  className="threat-progress-fill phishing-fill"
                  style={{ width: `${analysis.phishingPercent}%` }}
                />
              </div>

              <div className="threat-bar-label">
                <span>Legitimate</span>
                <strong>{analysis.legitimate} ({analysis.legitimatePercent.toFixed(1)}%)</strong>
              </div>
              <div className="threat-progress">
                <div
                  className="threat-progress-fill legitimate-fill"
                  style={{ width: `${analysis.legitimatePercent}%` }}
                />
              </div>
            </>
          )}
        </section>

        <section className="threat-panel">
          <div className="threat-panel-heading">
            <div>
              <h3>Risk Level Breakdown</h3>
              <p>Distribution of scan risk levels</p>
            </div>
            <TrendingUp />
          </div>

          <div className="risk-breakdown">
            <div>
              <span className="risk-dot high-dot" />
              <span>High Risk</span>
              <strong>{analysis.high}</strong>
            </div>
            <div>
              <span className="risk-dot medium-dot" />
              <span>Medium Risk</span>
              <strong>{analysis.medium}</strong>
            </div>
            <div>
              <span className="risk-dot low-dot" />
              <span>Low Risk</span>
              <strong>{analysis.low}</strong>
            </div>
          </div>
        </section>
      </div>

      <div className="threat-note">
        <AlertTriangle size={17} />
        <p>
          These statistics represent only URLs scanned in this browser.
          They are not global internet threat statistics or proof of
          real-world detection accuracy.
        </p>
      </div>
    </div>
  )
}

export default ThreatAnalysisPage
