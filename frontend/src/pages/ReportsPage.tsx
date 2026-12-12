
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import {
  Activity,
  ShieldCheck,
  FileText,
  Download,
  Target,
  TrendingUp,
  Database,
  BarChart3,
} from 'lucide-react'

type ScanRecord = {
  url: string
  prediction: string
  is_phishing: boolean
  risk_score: number
  risk_level: string
  scanned_at: string
}

const metrics = [
  { label: 'Test Accuracy', value: '99.60%', icon: Target },
  { label: 'Precision', value: '99.85%', icon: ShieldCheck },
  { label: 'Recall', value: '99.20%', icon: Activity },
  { label: 'F1 Score', value: '99.52%', icon: TrendingUp },
  { label: 'ROC-AUC', value: '99.80%', icon: BarChart3 },
]

function ReportsPage() {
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

  const phishing = scans.filter(scan => scan.is_phishing).length
  const legitimate = scans.length - phishing
  const highRisk = scans.filter(scan => scan.risk_level === 'High').length

  const downloadCSV = () => {
    if (!scans.length) {
      alert('No scan records available to export.')
      return
    }

    const headers = [
      'URL',
      'Prediction',
      'Phishing Risk (%)',
      'Risk Level',
      'Scanned At',
    ]

    const rows = scans.map(scan => [
      scan.url,
      scan.prediction,
      scan.risk_score,
      scan.risk_level,
      scan.scanned_at,
    ])

    const escapeCSV = (value: unknown) =>
      `"${String(value ?? '').replace(/"/g, '""')}"`

    const csv = [
      headers.map(escapeCSV).join(','),
      ...rows.map(row => row.map(escapeCSV).join(',')),
    ].join('\n')

    const blob = new Blob([csv], {
      type: 'text/csv;charset=utf-8;',
    })

    const link = document.createElement('a')
    const objectURL = URL.createObjectURL(blob)

    link.href = objectURL
    link.download = 'PhishGuard_Scan_Report.csv'
    link.click()

    URL.revokeObjectURL(objectURL)
  }

  return (
    <div className="threat-page">
      <div className="page-heading">
        <div>
          <span className="section-eyebrow">SYSTEM PERFORMANCE</span>
          <h1>Reports & Model Performance</h1>
          <p>Evaluate model performance and export your scan records.</p>
        </div>
        <div className="threat-live-label">
          <Activity size={15} />
          MODEL ANALYTICS
        </div>
      </div>

      <section className="threat-panel">
        <div className="threat-panel-heading">
          <div>
            <h3>ML Model Performance</h3>
            <p>Final held-out test results from the URL-based ML model.</p>
          </div>
          <Database />
        </div>

        <div className="report-metrics-grid">
          {metrics.map((metric, index) => {
            const Icon = metric.icon

            return (
              <motion.div
                className="report-metric-card"
                key={metric.label}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.07 }}
              >
                <Icon />
                <span>{metric.label}</span>
                <strong>{metric.value}</strong>
              </motion.div>
            )
          })}
        </div>

        <div className="report-model-info">
          <span>Selected algorithm</span>
          <strong>ExtraTrees Classifier</strong>
          <span>Input features</span>
          <strong>26 URL-based features</strong>
        </div>

        <p className="report-disclaimer">
          These are results on the project's held-out dataset test split,
          not a guarantee of real-world phishing detection performance.
        </p>
      </section>

      <section className="threat-panel report-scan-panel">
        <div className="threat-panel-heading">
          <div>
            <h3>Security Scan Report</h3>
            <p>Summary generated from your saved browser scan history.</p>
          </div>
          <FileText />
        </div>

        <div className="report-summary-grid">
          <div>
            <span>Total Scans</span>
            <strong>{scans.length}</strong>
          </div>
          <div>
            <span>Phishing Detected</span>
            <strong>{phishing}</strong>
          </div>
          <div>
            <span>Legitimate URLs</span>
            <strong>{legitimate}</strong>
          </div>
          <div>
            <span>High Risk Scans</span>
            <strong>{highRisk}</strong>
          </div>
        </div>

        <button
          className="domain-analyze-button report-export-button"
          onClick={downloadCSV}
        >
          <Download size={16} />
          Export Scan Report (CSV)
        </button>

        {scans.length === 0 && (
          <p className="report-disclaimer">
            Scan URLs first to generate a downloadable security report.
          </p>
        )}
      </section>
    </div>
  )
}

export default ReportsPage
