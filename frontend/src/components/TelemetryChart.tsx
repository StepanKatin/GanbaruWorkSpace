import { useMemo } from 'react'
import type { TelemetryPoint } from '../types/telemetry'

type Props = {
  points: TelemetryPoint[]
  height?: number
}

export function TelemetryChart({ points, height = 280 }: Props) {
  const { path, area, min, max, latest } = useMemo(() => {
    if (points.length === 0) {
      return { path: '', area: '', min: 0, max: 1, latest: null as number | null }
    }
    const values = points.map((p) => p.value)
    let lo = Math.min(...values)
    let hi = Math.max(...values)
    if (lo === hi) {
      lo -= 1
      hi += 1
    }
    const pad = (hi - lo) * 0.08
    lo -= pad
    hi += pad
    const w = 100
    const h = 100
    const coords = points.map((p, i) => {
      const x = points.length === 1 ? 0 : (i / (points.length - 1)) * w
      const y = h - ((p.value - lo) / (hi - lo)) * h
      return [x, y] as const
    })
    const line = coords.map(([x, y], i) => `${i === 0 ? 'M' : 'L'}${x.toFixed(2)},${y.toFixed(2)}`).join(' ')
    const areaPath = `${line} L${w},${h} L0,${h} Z`
    return {
      path: line,
      area: areaPath,
      min: lo,
      max: hi,
      latest: values[values.length - 1] ?? null,
    }
  }, [points])

  return (
    <div className="chart" style={{ ['--chart-h' as string]: `${height}px` }}>
      <div className="chart__meta">
        <span>min {min.toFixed(1)}</span>
        <span className="chart__latest">{latest == null ? '—' : latest.toFixed(2)}</span>
        <span>max {max.toFixed(1)}</span>
      </div>
      <svg
        className="chart__svg"
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
        role="img"
        aria-label="Telemetry chart"
      >
        <defs>
          <linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(200,16,46,0.35)" />
            <stop offset="100%" stopColor="rgba(200,16,46,0)" />
          </linearGradient>
        </defs>
        {area ? <path d={area} fill="url(#chartFill)" /> : null}
        {path ? (
          <path
            d={path}
            fill="none"
            stroke="var(--accent)"
            strokeWidth="1.2"
            vectorEffect="non-scaling-stroke"
          />
        ) : (
          <text x="50" y="50" textAnchor="middle" className="chart__empty">
            ждём точки…
          </text>
        )}
      </svg>
    </div>
  )
}
