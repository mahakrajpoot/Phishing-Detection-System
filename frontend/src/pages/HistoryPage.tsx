
import { useEffect, useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import {
  History,
  Search,
  ShieldCheck,
  AlertTriangle,
  Trash2,
  Clock3,
  Filter,
  ScanSearch,
} from 'lucide-react'

interface ScanRecord {
  url: string
  prediction: string
  is_phishing: boolean
  risk_score: number
  risk_level: string
  scanned_at: string
}

export default function HistoryPage() {
  const [scans, setScans] = useState<ScanRecord[]>([])
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')

  const loadHistory = () => {
    try {
      const saved = JSON.parse(
        localStorage.getItem('phishguard_scans') || '[]'
      )
      setScans(Array.isArray(saved) ? saved : [])
    } catch {
      setScans([])
    }
  }

  useEffect(() => {
    loadHistory()
  }, [])

  const filteredScans = useMemo(() => {
    return scans.filter((scan) => {
      const matchesSearch = scan.url
        .toLowerCase()
        .includes(search.toLowerCase())

      const matchesFilter =
        filter === 'All' ||
        (filter === 'Phishing' && scan.is_phishing) ||
        (filter === 'Legitimate' && !scan.is_phishing)

      return matchesSearch && matchesFilter
    })
  }, [scans, search, filter])

  const clearHistory = () => {
    if (scans.length === 0) return

    const confirmed = window.confirm(
      'Are you sure you want to clear all scan history?'
    )

    if (confirmed) {
      localStorage.removeItem('phishguard_scans')
      setScans([])
    }
  }

  const formatDate = (date: string) => {
    const parsed = new Date(date)

    if (Number.isNaN(parsed.getTime())) return 'Date unavailable'

    return parsed.toLocaleString()
  }

  return (
    <div className="history-page">
      <motion.div
        className="scanner-heading"
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="overview-eyebrow">
          <History size={14} /> SCAN RECORDS
        </div>

        <h1>Scan History</h1>

        <p>Review your previously analyzed URLs and their security results.</p>
      </motion.div>

      <div className="history-toolbar">
        <div className="history-search">
          <Search size={17} />
          <input
            type="text"
            placeholder="Search scanned URLs..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="history-filter">
          <Filter size={16} />
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="All">All Scans</option>
            <option value="Phishing">Phishing</option>
            <option value="Legitimate">Legitimate</option>
          </select>
        </div>

        <button
          className="history-clear-button"
          onClick={clearHistory}
          disabled={scans.length === 0}
        >
          <Trash2 size={15} /> Clear History
        </button>
      </div>

      <div className="history-summary">
        <div className="history-summary-card">
          <ScanSearch size={19} />
          <span>Total Records</span>
          <strong>{scans.length}</strong>
        </div>

        <div className="history-summary-card">
          <AlertTriangle size={19} />
          <span>Phishing</span>
          <strong>{scans.filter((s) => s.is_phishing).length}</strong>
        </div>

        <div className="history-summary-card">
          <ShieldCheck size={19} />
          <span>Legitimate</span>
          <strong>{scans.filter((s) => !s.is_phishing).length}</strong>
        </div>
      </div>

      <div className="history-table-panel">
        <div className="history-table-heading">
          <div>
            <h3>All Scanned URLs</h3>
            <p>{filteredScans.length} matching records</p>
          </div>
          <Clock3 size={19} />
        </div>

        {filteredScans.length === 0 ? (
          <div className="history-empty">
            <History size={36} />
            <h3>No matching records</h3>
            <p>Try changing your search or scan a new URL.</p>
          </div>
        ) : (
          <div className="history-table-scroll">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Website URL</th>
                  <th>Prediction</th>
                  <th>Risk Score</th>
                  <th>Risk Level</th>
                  <th>Scanned At</th>
                </tr>
              </thead>

              <tbody>
                {filteredScans.map((scan, index) => (
                  <tr key={`${scan.url}-${index}`}>
                    <td className="history-url">{scan.url}</td>

                    <td>
                      <span
                        className={`history-status ${
                          scan.is_phishing ? 'threat' : 'safe'
                        }`}
                      >
                        {scan.is_phishing ? (
                          <AlertTriangle size={13} />
                        ) : (
                          <ShieldCheck size={13} />
                        )}
                        {scan.prediction}
                      </span>
                    </td>

                    <td>{scan.risk_score}%</td>

                    <td>
                      <span className={`history-risk ${scan.risk_level.toLowerCase()}`}>
                        {scan.risk_level}
                      </span>
                    </td>

                    <td className="history-date">
                      {formatDate(scan.scanned_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <p className="history-disclaimer">
        <ShieldCheck size={14} />
        History is stored locally in this browser. It is not synced to a user
        account or server.
      </p>
    </div>
  )
}
