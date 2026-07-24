import { TelemetryChart } from '../components/TelemetryChart'
import { useTelemetrySocket } from '../hooks/useTelemetrySocket'

const statusLabel = {
  connecting: 'подключение…',
  live: 'live',
  error: 'ошибка',
  closed: 'нет связи',
} as const

export function TelemetryPage() {
  const { points, status, lastError, deviceId, metric } = useTelemetrySocket()

  return (
    <div className="page">
      <header className="page__header">
        <h1 className="page__title">Telemetry</h1>
        <p className="page__subtitle">
          Live-поток по WebSocket. Сейчас — мок с main_panel; позже тот же канал от IoT-микросервиса.
        </p>
      </header>

      <div className="telemetry-bar">
        <span className={`pill pill--${status}`}>{statusLabel[status]}</span>
        <span className="muted">
          {deviceId ?? 'device —'} · {metric ?? 'metric —'} · {points.length} pts
        </span>
      </div>

      <TelemetryChart points={points} />

      {lastError ? <p className="form-error">{lastError}</p> : null}

      <p className="muted telemetry-hint">
        Контракт: <code>WS /ws/telemetry</code> → JSON{' '}
        <code>{`{ ts, device_id, metric, value }`}</code>
      </p>
    </div>
  )
}
