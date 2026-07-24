import { useEffect, useState } from 'react'
import { getTelegramLink } from '../api/auth'
import { ApiError } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import { nextcloudUrl } from '../config'
import type { TelegramLink } from '../types'

export function HomePage() {
  const { user, refresh } = useAuth()
  const [link, setLink] = useState<TelegramLink | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loadingLink, setLoadingLink] = useState(false)
  const ncUrl = nextcloudUrl()

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      setLoadingLink(true)
      try {
        const data = await getTelegramLink()
        if (!cancelled) setLink(data)
      } catch (e) {
        if (!cancelled) {
          setError(
            e instanceof ApiError
              ? String(e.detail)
              : 'Не удалось получить ссылку Telegram',
          )
        }
      } finally {
        if (!cancelled) setLoadingLink(false)
      }
    })()
    return () => {
      cancelled = true
    }
  }, [])

  if (!user) return null

  const tgBound = Boolean(user.tg_id)

  return (
    <div className="page">
      <header className="page__header">
        <h1 className="page__title">Профиль</h1>
        <p className="page__subtitle">
          Аккаунт в панели, Nextcloud и привязка Telegram для уведомлений о задачах.
        </p>
      </header>

      <section className="profile" aria-label="Профиль">
        <dl className="profile__grid">
          <div>
            <dt>Имя</dt>
            <dd>{user.name}</dd>
          </div>
          <div>
            <dt>Логин</dt>
            <dd>{user.login}</dd>
          </div>
          <div>
            <dt>Отдел</dt>
            <dd>{user.departament}</dd>
          </div>
          <div>
            <dt>Роль</dt>
            <dd>{user.role}</dd>
          </div>
          <div>
            <dt>Telegram</dt>
            <dd>{tgBound ? user.tg_id : 'не привязан'}</dd>
          </div>
        </dl>
      </section>

      <section className="telegram" aria-label="Nextcloud">
        <h2>Nextcloud</h2>
        <p>Календари и задачи команды. Откроется в новой вкладке.</p>
        <div className="telegram__actions">
          <a className="btn btn--primary" href={ncUrl} target="_blank" rel="noreferrer">
            Открыть Nextcloud
          </a>
        </div>
      </section>

      <section className="telegram" aria-label="Telegram">
        <h2>Уведомления</h2>
        <p>
          {tgBound
            ? 'Telegram уже привязан. Можно открыть бота снова или обновить статус после /start.'
            : 'Открой бота по ссылке и нажми Start — привяжем chat id к аккаунту.'}
        </p>

        <div className="telegram__actions">
          {link ? (
            <a
              className="btn btn--primary"
              href={link.bot_url}
              target="_blank"
              rel="noreferrer"
            >
              Открыть Telegram-бота
            </a>
          ) : (
            <button className="btn btn--primary" type="button" disabled>
              {loadingLink ? 'Готовим ссылку…' : 'Ссылка недоступна'}
            </button>
          )}
          <button className="btn btn--ghost" type="button" onClick={() => refresh()}>
            Обновить профиль
          </button>
        </div>
        {error ? <p className="form-error">{error}</p> : null}
      </section>
    </div>
  )
}
