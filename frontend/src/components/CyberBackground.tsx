
import { useEffect, useRef } from 'react'

interface Particle {
  x: number
  y: number
  vx: number
  vy: number
  radius: number
}

export default function CyberBackground() {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')

    if (!canvas || !ctx) return

    let animationId = 0
    let particles: Particle[] = []
    let width = 0
    let height = 0

    const reducedMotion = window.matchMedia(
      '(prefers-reduced-motion: reduce)'
    ).matches

    const createParticles = () => {
      width = window.innerWidth
      height = window.innerHeight

      const dpr = Math.min(window.devicePixelRatio || 1, 2)

      canvas.width = width * dpr
      canvas.height = height * dpr
      canvas.style.width = `${width}px`
      canvas.style.height = `${height}px`

      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

      const count = Math.min(
        Math.floor((width * height) / 14000),
        85
      )

      particles = Array.from({ length: count }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        radius: Math.random() * 1.7 + 0.7,
      }))
    }

    const draw = () => {
      ctx.clearRect(0, 0, width, height)

      // Draw connected network lines
      particles.forEach((particle, i) => {
        for (let j = i + 1; j < particles.length; j++) {
          const other = particles[j]
          const dx = particle.x - other.x
          const dy = particle.y - other.y
          const distance = Math.sqrt(dx * dx + dy * dy)

          if (distance < 145) {
            const opacity = (1 - distance / 145) * 0.22

            ctx.beginPath()
            ctx.moveTo(particle.x, particle.y)
            ctx.lineTo(other.x, other.y)
            ctx.strokeStyle = `rgba(139, 92, 246, ${opacity})`
            ctx.lineWidth = 0.8
            ctx.stroke()
          }
        }
      })

      // Draw glowing particles
      particles.forEach((particle) => {
        ctx.beginPath()
        ctx.arc(
          particle.x,
          particle.y,
          particle.radius,
          0,
          Math.PI * 2
        )

        ctx.fillStyle = 'rgba(190, 150, 255, 0.85)'
        ctx.shadowBlur = 12
        ctx.shadowColor = '#8b5cf6'
        ctx.fill()
        ctx.shadowBlur = 0

        if (!reducedMotion) {
          particle.x += particle.vx
          particle.y += particle.vy

          if (particle.x < 0 || particle.x > width) {
            particle.vx *= -1
          }

          if (particle.y < 0 || particle.y > height) {
            particle.vy *= -1
          }
        }
      })

      if (!reducedMotion) {
        animationId = requestAnimationFrame(draw)
      }
    }

    createParticles()
    draw()

    const handleResize = () => {
      createParticles()
      if (reducedMotion) draw()
    }

    window.addEventListener('resize', handleResize)

    return () => {
      cancelAnimationFrame(animationId)
      window.removeEventListener('resize', handleResize)
    }
  }, [])

  return (
    <div className="cyber-background" aria-hidden="true">
      <div className="cyber-grid" />
      <div className="cyber-glow cyber-glow-violet" />
      <div className="cyber-glow cyber-glow-crimson" />
      <canvas ref={canvasRef} className="cyber-canvas" />
    </div>
  )
}
