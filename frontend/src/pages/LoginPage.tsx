import { useState, type FormEvent } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { ApiError } from '../api/client'

export function LoginPage() {
  const { user, loading, login } = useAuth()
  const navigate = useNavigate()
  const [loginId, setLoginId] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  if (!loading && user) {
    return <Navigate to="/" replace />
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      await login(loginId.trim(), password)
      navigate('/', { replace: true })
    } catch (err) {
      if (err instanceof ApiError) {
        setError(
          typeof err.detail === 'string'
            ? err.detail
            : 'Неверный логин или пароль',
        )
      } else {
        setError('Не удалось войти. Проверь, что API запущен.')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="login">
      <div className="login__atmosphere" aria-hidden />
      <div className="login__stage">
        <p className="login__eyebrow">Work Space</p>
        <h1 className="login__brand">
          Ganbaru
          <span className="login__brand-mark" aria-hidden />
        </h1>
        <p className="login__lead">
          Панель команды: задачи Nextcloud, роли и уведомления в Telegram.
        </p>

        <form className="login__form" onSubmit={onSubmit}>
          <label className="field">
            <span>Логин</span>
            <input
              autoComplete="username"
              value={loginId}
              onChange={(e) => setLoginId(e.target.value)}
              pattern="[A-Za-z]+"
              minLength={4}
              required
              placeholder="admin"
            />
          </label>
          <label className="field">
            <span>Пароль</span>
            <input
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={5}
              required
            />
          </label>
          {error ? <p className="form-error">{error}</p> : null}
          <button className="btn btn--primary" type="submit" disabled={submitting}>
            {submitting ? 'Вход…' : 'Войти'}
          </button>
        </form>
      </div>
    </main>
  )
}
