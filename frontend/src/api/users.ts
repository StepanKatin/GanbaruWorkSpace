import { api } from './client'
import type { CreateUserPayload, UpdateUserPayload, User } from '../types'

export function listUsers() {
  return api<User[]>('/users')
}

export function createUser(payload: CreateUserPayload) {
  return api<User>('/users', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateUser(unicId: string, payload: UpdateUserPayload) {
  return api<User>(`/users/${unicId}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function deleteUser(unicId: string) {
  return api<void>(`/users/${unicId}`, { method: 'DELETE' })
}
