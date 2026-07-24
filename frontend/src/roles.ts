/** Роли панели (совпадают с бэкенд-контрактом). */
export const ROLES = ['admin', 'manager', 'worker'] as const
export type Role = (typeof ROLES)[number]

export function isAdmin(role: string): boolean {
  return role === 'admin'
}
