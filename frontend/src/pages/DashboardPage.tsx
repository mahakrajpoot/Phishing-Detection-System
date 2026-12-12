
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import {
  ShieldCheck,
  ScanSearch,
  AlertTriangle,
  Activity,
  ArrowRight,
  Radar,
  Clock3,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'

interface ScanRecord {
  url: string
  prediction: string
  is_phishing: boolean
  risk_score: number
  risk_level: string
  scanned_at: string
}

export default function DashboardPage() {
  const navigate = useNavigate()
  const [scans, setScans] = useState<ScanRecord[]>([])

  useEffect(() => {
    try {
      const saved = JSON.parse(
        localStorage.getItem('phishguard_scans') || '[]'
      )
      if (Array.isArray(saved)) setScans(saved)
    } catch {
      setScans([])
    }
  }, [])

  const totalScans = scans.length
  const threats = scans.filter((scan) => scan.is_phishing).length
  const legitimate = scans.filter((scan) => !scan.is_phishing).length

  const stats = [
    {
      title: 'Total URLs Scanned',
      value: totalScans,
      note: 'Your scan activity',
      icon: ScanSearch,
      color: 'violet',
    },
    {
      title: 'Threats Detected',
      value: threats,
      note: 'Phishing predictions',
      icon: AlertTriangle,
      color: 'red',
    },
    {
      title: 'Legitimate URLs',
      value: legitimate,
      note: 'Classified as legitimate',
      icon: ShieldCheck,
      color: 'green',
    },
    {
      title: 'Detection Engine',
      value: 'Ready',
      note: 'ML model status',
      icon: Activity,
      color: 'amber',
    },
  ]

  return (
    <div className="overview-page">
      <motion.div
        className="overview-heading"
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div>
          <div className="overview-eyebrow">
            <Radar size={14} /> SECURITY COMMAND CENTER
          </div>
          <h1>Dashboard Overview</h1>
          <p>
            Monitor your URL security scans and identify potential threats.
          </p>
        </div>

        <button
          className="primary-scan-button"
          onClick={() => navigate('/dashboard/scanner')}
        >
          <ScanSearch size={17} />
          Scan a URL
          <ArrowRight size={16} />
        </button>
      </motion.div>

      <div className="dashboard-stats">
        {stats.map((stat, index) => {
          const Icon = stat.icon

          return (
            <motion.div
              className={`dashboard-stat-card ${stat.color}`}
              key={stat.title}
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <div className="stat-card-top">
                <span>{stat.title}</span>
                <div className="stat-icon">
                  <Icon size={19} />
                </div>
              </div>

              <h2>{stat.value}</h2>
              <p>{stat.note}</p>
            </motion.div>
          )
        })}
      </div>

      <div className="dashboard-content-grid">
        <motion.div
          className="dashboard-panel scanner-welcome"
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="panel-eyebrow">
            <ShieldCheck size={15} />
            AI-POWERED PROTECTION
          </div>

          <h2>Stay One Step Ahead of Phishing.</h2>

          <p>
            Analyze suspicious URLs using our machine learning detection
            engine. Get risk scores and understandable security insights.
          </p>

          <button
            className="panel-action"
            onClick={() => navigate('/dashboard/scanner')}
          >
            Start URL Analysis <ArrowRight size={16} />
          </button>

          <div className="welcome-decoration">
            <ShieldCheck size={105} />
          </div>
        </motion.div>

        <motion.div
          className="dashboard-panel activity-panel"
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="panel-title">
            <div>
              <h3>Recent Activity</h3>
              <p>Your latest security operations</p>
            </div>
            <Clock3 size={19} />
          </div>

          {scans.length === 0 ? (
            <div className="empty-activity">
              <div className="empty-activity-icon">
                <ScanSearch size={27} />
              </div>
              <h4>No scans yet</h4>
              <p>
                Your URL scanning activity will appear here after your first scan.
              </p>
              <button onClick={() => navigate('/dashboard/scanner')}>
                Scan your first URL
              </button>
            </div>
          ) : (
            <div className="recent-scan-list">
              {scans.slice(0, 4).map((scan, index) => (
                <div className="recent-scan-item" key={`${scan.url}-${index}`}>
                  <div className="recent-scan-icon">
                    {scan.is_phishing ? (
                      <AlertTriangle size={17} />
                    ) : (
                      <ShieldCheck size={17} />
                    )}
                  </div>

                  <div className="recent-scan-details">
                    <strong>{scan.url}</strong>
                    <span>
                      {scan.prediction} · Risk {scan.risk_score}%
                    </span>
                  </div>

                  <span
                    className={`recent-scan-status ${
                      scan.is_phishing ? 'threat' : 'safe'
                    }`}
                  >
                    {scan.risk_level}
                  </span>
                </div>
              ))}
            </div>
          )}
        </motion.div>
      </div>

      <div className="dashboard-footer-note">
        <ShieldCheck size={15} />
        Statistics reflect scans saved in this browser only. ML predictions
        do not guarantee website safety.
      </div>
    </div>
  )
}

