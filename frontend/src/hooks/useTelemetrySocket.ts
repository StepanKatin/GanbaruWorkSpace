import { useEffect, useRef, useState } from 'react'
import type { TelemetryPoint } from '../types/telemetry'

const MAX_POINTS = 60

type Status = 'connecting' | 'live' | 'error' | 'closed'

function wsUrl(): string {
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${proto}//${window.location.host}/ws/telemetry`
}

export function useTelemetrySocket() {
  const [points, setPoints] = useState<TelemetryPoint[]>([])
  const [status, setStatus] = useState<Status>('connecting')
  const [lastError, setLastError] = useState<string | null>(null)
  const [deviceId, setDeviceId] = useState<string | null>(null)
  const [metric, setMetric] = useState<string | null>(null)
  const wsRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    let stopped = false
    let retryTimer: number | undefined
    let attempt = 0

    const connect = () => {
      if (stopped) return
      setStatus('connecting')
      const ws = new WebSocket(wsUrl())
      wsRef.current = ws

      ws.onopen = () => {
        attempt = 0
        setStatus('live')
        setLastError(null)
      }

      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(String(ev.data)) as TelemetryPoint
          if (typeof data.value !== 'number' || !data.ts) return
          setDeviceId(data.device_id ?? null)
          setMetric(data.metric ?? null)
          setPoints((prev) => [...prev, data].slice(-MAX_POINTS))
        } catch {
          // ignore malformed
        }
      }

      ws.onerror = () => {
        setLastError('WebSocket error')
      }

      ws.onclose = () => {
        setStatus('closed')
        wsRef.current = null
        if (stopped) return
        attempt += 1
        const delay = Math.min(8000, 600 * 2 ** Math.min(attempt, 4))
        setLastError(`Соединение закрыто, переподключение через ${Math.round(delay / 1000)}с`)
        retryTimer = window.setTimeout(connect, delay)
      }
    }

    connect()

    return () => {
      stopped = true
      if (retryTimer) window.clearTimeout(retryTimer)
      wsRef.current?.close()
    }
  }, [])

  return { points, status, lastError, deviceId, metric }
}
