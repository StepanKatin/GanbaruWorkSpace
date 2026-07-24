import { useEffect, useState, type FormEvent } from 'react'
import {
  createUser,
  deleteUser,
  listUsers,
  updateUser,
} from '../api/users'
import { ApiError } from '../api/client'
import { ROLES } from '../roles'
import type { User } from '../types'
import { fieldRules, formatApiDetail, isRole } from '../validation'

const emptyCreate = {
  name: '',
  login: '',
  departament: '',
  role: 'worker',
  password: '',
  tg_id: '',
}

type EditForm = {
  departament: string
  role: string
  tg_id: string
  password: string
}

function emptyEdit(user: User): EditForm {
  return {
    departament: user.departament,
    role: isRole(user.role) ? user.role : 'worker',
    tg_id: user.tg_id ?? '',
    password: '',
  }
}

export function UsersPage() {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [form, setForm] = useState(emptyCreate)
  const [creating, setCreating] = useState(false)
  const [editing, setEditing] = useState<User | null>(null)
  const [editForm, setEditForm] = useState<EditForm | null>(null)
  const [saving, setSaving] = useState(false)

  async function load() {
    setLoading(true)
    setError(null)
    try {
      setUsers(await listUsers())
    } catch (e) {
      setError(e instanceof ApiError ? formatApiDetail(e.detail) : 'Ошибка загрузки')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load()
  }, [])

  function openEdit(user: User) {
    setEditing(user)
    setEditForm(emptyEdit(user))
    setError(null)
  }

  function closeEdit() {
    setEditing(null)
    setEditForm(null)
  }

  async function onCreate(e: FormEvent) {
    e.preventDefault()
    setCreating(true)
    setError(null)
    try {
      await createUser({
        name: form.name,
        login: form.login,
        departament: form.departament,
        role: form.role,
        password: form.password,
        tg_id: form.tg_id.trim() ? form.tg_id.trim() : null,
      })
      setForm(emptyCreate)
      await load()
    } catch (err) {
      setError(err instanceof ApiError ? formatApiDetail(err.detail) : 'Не создали пользователя')
    } finally {
      setCreating(false)
    }
  }

  async function onPatch(e: FormEvent) {
    e.preventDefault()
    if (!editing || !editForm) return
    setSaving(true)
    setError(null)

    const payload: {
      departament?: string
      role?: string
      tg_id?: string | null
      password?: string
    } = {}

    if (editForm.departament !== editing.departament) {
      payload.departament = editForm.departament
    }
    if (editForm.role !== editing.role) {
      payload.role = editForm.role
    }
    const nextTg = editForm.tg_id.trim()
    const prevTg = editing.tg_id ?? ''
    if (nextTg !== prevTg) {
      // бэк: tg_id min_length=1 — пустую строку шлём как null нельзя через UpdateUser
      // (None = не трогать). Чтобы очистить tg_id нужен отдельный контракт;
      // пока: пустое поле = не отправляем; значение = PATCH.
      if (nextTg) payload.tg_id = nextTg
    }
    if (editForm.password) {
      payload.password = editForm.password
    }

    if (Object.keys(payload).length === 0) {
      setError('Нет изменений для PATCH')
      setSaving(false)
      return
    }

    try {
      await updateUser(editing.unic_id, payload)
      closeEdit()
      await load()
    } catch (err) {
      setError(err instanceof ApiError ? formatApiDetail(err.detail) : 'Не обновили')
    } finally {
      setSaving(false)
    }
  }

  async function onDelete(user: User) {
    if (!confirm(`Удалить ${user.login}?`)) return
    setError(null)
    try {
      await deleteUser(user.unic_id)
      if (editing?.unic_id === user.unic_id) closeEdit()
      await load()
    } catch (err) {
      setError(err instanceof ApiError ? formatApiDetail(err.detail) : 'Не удалили')
    }
  }

  return (
    <div className="page">
      <header className="page__header">
        <h1 className="page__title">Пользователи</h1>
        <p className="page__subtitle">
          Create / PATCH / Delete. Роли: admin, manager, worker. Валидация как в schemas.py.
        </p>
      </header>

      {error ? <p className="form-error">{error}</p> : null}

      <section className="users-create" aria-label="Создать пользователя">
        <h2>Новый пользователь (POST)</h2>
        <form className="users-create__form" onSubmit={onCreate}>
          <label className="field">
            <span>Имя</span>
            <input
              required
              pattern={fieldRules.name.pattern}
              minLength={fieldRules.name.min}
              maxLength={fieldRules.name.max}
              title={fieldRules.name.title}
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
          </label>
          <label className="field">
            <span>Логин</span>
            <input
              required
              pattern={fieldRules.login.pattern}
              minLength={fieldRules.login.min}
              maxLength={fieldRules.login.max}
              title={fieldRules.login.title}
              value={form.login}
              onChange={(e) => setForm({ ...form, login: e.target.value })}
            />
          </label>
          <label className="field">
            <span>Отдел</span>
            <input
              required
              pattern={fieldRules.departament.pattern}
              minLength={fieldRules.departament.min}
              maxLength={fieldRules.departament.max}
              title={fieldRules.departament.title}
              value={form.departament}
              onChange={(e) => setForm({ ...form, departament: e.target.value })}
            />
          </label>
          <label className="field">
            <span>Роль</span>
            <select
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
            >
              {ROLES.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            <span>Пароль</span>
            <input
              type="password"
              required
              minLength={fieldRules.password.min}
              maxLength={fieldRules.password.max}
              title={fieldRules.password.title}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
          </label>
          <label className="field">
            <span>Telegram id</span>
            <input
              minLength={fieldRules.tg_id.min}
              maxLength={fieldRules.tg_id.max}
              title={fieldRules.tg_id.title}
              value={form.tg_id}
              onChange={(e) => setForm({ ...form, tg_id: e.target.value })}
              placeholder="опционально"
            />
          </label>
          <button className="btn btn--primary" type="submit" disabled={creating}>
            {creating ? 'Создаём…' : 'Создать'}
          </button>
        </form>
        <p className="muted field-hint">
          name/login — только A–Z; departament — A–Z и _. Без кириллицы (так в API).
        </p>
      </section>

      {editing && editForm ? (
        <section className="users-edit" aria-label="Редактировать пользователя">
          <h2>
            PATCH: {editing.login} <span className="muted">({editing.name})</span>
          </h2>
          <form className="users-create__form" onSubmit={onPatch}>
            <label className="field">
              <span>Отдел</span>
              <input
                required
                pattern={fieldRules.departament.pattern}
                minLength={fieldRules.departament.min}
                maxLength={fieldRules.departament.max}
                title={fieldRules.departament.title}
                value={editForm.departament}
                onChange={(e) => setEditForm({ ...editForm, departament: e.target.value })}
              />
            </label>
            <label className="field">
              <span>Роль</span>
              <select
                value={editForm.role}
                onChange={(e) => setEditForm({ ...editForm, role: e.target.value })}
              >
                {ROLES.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              <span>Telegram id</span>
              <input
                minLength={fieldRules.tg_id.min}
                maxLength={fieldRules.tg_id.max}
                title={fieldRules.tg_id.title}
                value={editForm.tg_id}
                onChange={(e) => setEditForm({ ...editForm, tg_id: e.target.value })}
                placeholder="оставить пустым = не менять"
              />
            </label>
            <label className="field">
              <span>Новый пароль</span>
              <input
                type="password"
                minLength={fieldRules.password.min}
                maxLength={fieldRules.password.max}
                title={fieldRules.password.title}
                value={editForm.password}
                onChange={(e) => setEditForm({ ...editForm, password: e.target.value })}
                placeholder="пусто = не менять"
              />
            </label>
            <button className="btn btn--primary" type="submit" disabled={saving}>
              {saving ? 'Сохраняем…' : 'Сохранить PATCH'}
            </button>
            <button className="btn btn--ghost" type="button" onClick={closeEdit}>
              Отмена
            </button>
          </form>
          <p className="muted field-hint">
            login/name через PATCH не меняются (так в UpdateUser на бэке). Очистка tg_id пока не
            поддерживается API (null = «не трогать»).
          </p>
        </section>
      ) : null}

      <section className="users-table-wrap" aria-label="Список">
        <h2>Список</h2>
        {loading ? (
          <p className="muted">Загрузка…</p>
        ) : (
          <table className="users-table">
            <thead>
              <tr>
                <th>Логин</th>
                <th>Имя</th>
                <th>Отдел</th>
                <th>Роль</th>
                <th>TG</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.unic_id} className={editing?.unic_id === u.unic_id ? 'is-editing' : undefined}>
                  <td>{u.login}</td>
                  <td>{u.name}</td>
                  <td>{u.departament}</td>
                  <td>{u.role}</td>
                  <td>{u.tg_id ?? '—'}</td>
                  <td className="users-table__actions">
                    <button
                      className="btn btn--ghost btn--small"
                      type="button"
                      onClick={() => openEdit(u)}
                    >
                      Изменить
                    </button>
                    <button
                      className="btn btn--ghost btn--small"
                      type="button"
                      onClick={() => void onDelete(u)}
                    >
                      Удалить
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  )
}
