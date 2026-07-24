import { ROLES, type Role } from './roles'

/** Зеркало schemas.py CreateUser / UpdateUser (паттерны бэка). */
export const fieldRules = {
  name: {
    min: 2,
    max: 50,
    pattern: '^[A-Za-z]+$',
    title: 'Только латиница, 2–50 символов',
  },
  login: {
    min: 4,
    max: 100,
    pattern: '^[A-Za-z]+$',
    title: 'Только латиница, 4–100 символов',
  },
  departament: {
    min: 2,
    max: 100,
    pattern: '^[A-Za-z_]+$',
    title: 'Латиница и _, 2–100 символов',
  },
  password: {
    min: 5,
    max: 50,
    title: '5–50 символов',
  },
  tg_id: {
    min: 1,
    max: 50,
    title: '1–50 символов, или пусто',
  },
} as const

export function isRole(value: string): value is Role {
  return (ROLES as readonly string[]).includes(value)
}

export function formatApiDetail(detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (item && typeof item === 'object' && 'msg' in item) {
          const loc = Array.isArray((item as { loc?: unknown }).loc)
            ? (item as { loc: unknown[] }).loc.filter((x) => x !== 'body').join('.')
            : ''
          const msg = String((item as { msg: unknown }).msg)
          return loc ? `${loc}: ${msg}` : msg
        }
        return String(item)
      })
      .join('; ')
  }
  if (detail && typeof detail === 'object') return JSON.stringify(detail)
  return 'Ошибка запроса'
}
