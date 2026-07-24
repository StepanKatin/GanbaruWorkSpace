import { api } from './client'
import type { TelegramLink, User } from '../types'

export function login(login: string, password: string) {
  return api<User>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ login, password }),
  })
}

export function logout() {
  return api<void>('/auth/logout', { method: 'POST' })
}

export function getMe() {
  return api<User>('/auth/me')
}

export function getTelegramLink() {
  return api<TelegramLink>('/auth/telegram-link')
}
