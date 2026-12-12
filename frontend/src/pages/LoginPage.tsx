
import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  ShieldCheck,
  Mail,
  LockKeyhole,
  Eye,
  EyeOff,
  ArrowRight,
  ArrowLeft,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import CyberBackground from '../components/CyberBackground'

export default function LoginPage() {
  const navigate = useNavigate()

  const [isSignup, setIsSignup] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')

  
const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
  e.preventDefault()
  navigate('/dashboard')
}


  return (
    <main className="auth-page">
      <CyberBackground />

      <button className="auth-back" onClick={() => navigate('/')}>
        <ArrowLeft size={17} /> Back to Home
      </button>

      <div className="auth-content">
        <motion.div
          className="auth-card"
          initial={{ opacity: 0, y: 25 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="auth-brand">
            <div className="auth-brand-icon">
              <ShieldCheck size={27} />
            </div>
            <span>PhishGuard<span className="brand-ai"> AI</span></span>
          </div>

          <div className="auth-heading">
            <span className="section-eyebrow">
              YOUR SECURITY STARTS HERE
            </span>
            <h1>{isSignup ? 'Create Account' : 'Welcome Back'}</h1>
            <p>
              {isSignup
                ? 'Create your account to access your security dashboard.'
                : 'Sign in to continue to your security dashboard.'}
            </p>
          </div>

          <div className="auth-tabs">
            <button
              className={!isSignup ? 'active' : ''}
              onClick={() => setIsSignup(false)}
              type="button"
            >
              Sign In
            </button>
            <button
              className={isSignup ? 'active' : ''}
              onClick={() => setIsSignup(true)}
              type="button"
            >
              Sign Up
            </button>
          </div>

          <form className="auth-form" onSubmit={handleSubmit}>
            {isSignup && (
              <label>
                Full Name
                <div className="auth-input-wrap">
                  <input
                    type="text"
                    placeholder="Enter your full name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    required
                  />
                </div>
              </label>
            )}

            <label>
              Email Address
              <div className="auth-input-wrap">
                <Mail size={17} />
                <input
                  type="email"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </label>

            <label>
              Password
              <div className="auth-input-wrap">
                <LockKeyhole size={17} />
                <input
                  type={showPassword ? 'text' : 'password'}
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  minLength={6}
                  required
                />
                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label="Toggle password visibility"
                >
                  {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                </button>
              </div>
            </label>

            {!isSignup && (
              <div className="auth-extra">
                <label className="remember-option">
                  <input type="checkbox" />
                  Remember me
                </label>
                <span>Forgot password?</span>
              </div>
            )}

            <button className="auth-submit" type="submit">
              {isSignup ? 'Create Account' : 'Sign In'}
              <ArrowRight size={17} />
            </button>
          </form>

          <div className="auth-switch">
            {isSignup
              ? 'Already have an account?'
              : "Don't have an account?"}
            <button onClick={() => setIsSignup(!isSignup)}>
              {isSignup ? 'Sign In' : 'Sign Up'}
            </button>
          </div>

          <div className="auth-security">
            <LockKeyhole size={14} />
            Secure access to your PhishGuard workspace
          </div>
        </motion.div>
      </div>
    </main>
  )
}
