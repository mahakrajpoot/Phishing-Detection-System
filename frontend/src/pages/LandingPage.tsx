
import { motion } from 'framer-motion'
import {
  ArrowRight,
  ShieldCheck,
  ScanSearch,
  Activity,
  LockKeyhole,
  Network,
  Radar,
  Zap,
  ChevronRight,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import CyberBackground from '../components/CyberBackground'

const features = [
  {
    icon: ScanSearch,
    title: 'AI-Powered URL Scanning',
    description:
      'Analyze suspicious URLs using a machine learning classification model.',
  },
  {
    icon: Radar,
    title: 'Intelligent Risk Assessment',
    description:
      'Understand phishing probability through an easy-to-read risk score.',
  },
  {
    icon: Activity,
    title: 'Threat Insights',
    description:
      'Get clear classification results and useful security insights.',
  },
  {
    icon: LockKeyhole,
    title: 'Security Awareness',
    description:
      'Make more informed decisions before trusting unfamiliar links.',
  },
]

export default function LandingPage() {
  const navigate = useNavigate()

  return (
    <main className="landing-page">
      <CyberBackground />

      <div className="landing-content">
        <nav className="navbar">
          <div className="brand" onClick={() => navigate('/')}>
            <div className="brand-icon">
              <ShieldCheck size={23} />
            </div>
            <span>PhishGuard<span className="brand-ai"> AI</span></span>
          </div>

          <div className="nav-links">
            <a href="#features">Features</a>
            <a href="#technology">Technology</a>
          </div>

          <div className="nav-actions">
            <button
              className="nav-login"
              onClick={() => navigate('/login')}
            >
              Log in
            </button>
            <button
              className="nav-signup"
              onClick={() => navigate('/login')}
            >
              Get Started <ArrowRight size={15} />
            </button>
          </div>
        </nav>

        <section className="hero-section">
          <motion.div
            className="hero-left"
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="hero-badge">
              <span className="status-dot" />
              MACHINE LEARNING POWERED SECURITY
            </div>

            <h1>
              Don't Trust.
              <br />
              <span className="gradient-text">Verify First.</span>
              <br />
              Stay Protected.
            </h1>

            <p className="hero-description">
              Detect suspicious URLs before they become a threat.
              PhishGuard AI uses machine learning to analyze URLs
              and provide intelligent phishing risk assessments.
            </p>

            <div className="hero-buttons">
              <button
                className="primary-cta"
                onClick={() => navigate('/login')}
              >
                Start Scanning <ArrowRight size={18} />
              </button>

              <a href="#features" className="secondary-cta">
                Explore Features <ChevronRight size={17} />
              </a>
            </div>

            <div className="hero-trust">
              <div className="trust-item">
                <ShieldCheck size={17} />
                ML-Based Detection
              </div>
              <div className="trust-item">
                <Zap size={17} />
                Fast Analysis
              </div>
              <div className="trust-item">
                <LockKeyhole size={17} />
                Security Insights
              </div>
            </div>
          </motion.div>

          <motion.div
            className="hero-visual"
            initial={{ opacity: 0, scale: 0.88 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1, delay: 0.2 }}
          >
            <div className="radar-card">
              <div className="radar-top">
                <div>
                  <span className="radar-label">SECURITY SYSTEM</span>
                  <h3>Threat Detection</h3>
                </div>
                <span className="radar-live">
                  <span className="status-dot" /> SYSTEM READY
                </span>
              </div>

              <div className="radar-display">
                <div className="radar-ring ring-one" />
                <div className="radar-ring ring-two" />
                <div className="radar-ring ring-three" />
                <div className="radar-sweep" />
                <div className="radar-center">
                  <ShieldCheck size={38} />
                </div>
                <span className="radar-point point-one" />
                <span className="radar-point point-two" />
                <span className="radar-point point-three" />
              </div>

              <div className="radar-footer">
                <div>
                  <span className="footer-label">DETECTION ENGINE</span>
                  <strong>Machine Learning</strong>
                </div>
                <Network size={23} className="network-icon" />
              </div>

              <div className="visual-disclaimer">
                <span className="status-dot" />
                Visual preview · No live scan running
              </div>
            </div>

            <div className="floating-chip chip-top">
              <ShieldCheck size={17} />
              <span>Intelligent Protection</span>
            </div>

            <div className="floating-chip chip-bottom">
              <Activity size={17} />
              <span>URL Risk Analysis</span>
            </div>
          </motion.div>
        </section>

        <section className="features-section" id="features">
          <div className="section-heading">
            <span className="section-eyebrow">BUILT FOR DIGITAL SAFETY</span>
            <h2>
              Security that thinks
              <span className="gradient-text"> ahead.</span>
            </h2>
            <p>
              Powerful detection capabilities designed to help
              you identify suspicious links.
            </p>
          </div>

          <div className="features-grid">
            {features.map((feature, index) => {
              const Icon = feature.icon

              return (
                <motion.div
                  className="feature-card"
                  key={feature.title}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.12 }}
                >
                  <div className="feature-icon">
                    <Icon size={23} />
                  </div>
                  <h3>{feature.title}</h3>
                  <p>{feature.description}</p>
                </motion.div>
              )
            })}
          </div>
        </section>

        <section className="technology-section" id="technology">
          <div className="technology-card">
            <div className="technology-icon">
              <Network size={28} />
            </div>
            <div>
              <span className="section-eyebrow">THE TECHNOLOGY</span>
              <h2>Powered by Machine Learning</h2>
              <p>
                A URL feature extraction pipeline combined with
                an Extra Trees classification model trained on
                the PhiUSIIL phishing URL dataset.
              </p>
            </div>
          </div>
        </section>

        <footer className="landing-footer">
          <div className="brand footer-brand">
            <ShieldCheck size={20} />
            <span>PhishGuard<span className="brand-ai"> AI</span></span>
          </div>
          <p>Building a safer digital experience.</p>
          <span>© 2026 PhishGuard AI</span>
        </footer>
      </div>
    </main>
  )
}
