export type User = {
  unic_id: string
  name: string
  departament: string
  role: string
  tg_id: string | null
  login: string
}

export type TelegramLink = {
  bot_url: string
  unic_id: string
}

export type CreateUserPayload = {
  name: string
  departament: string
  role: string
  login: string
  password: string
  tg_id?: string | null
}

export type UpdateUserPayload = {
  departament?: string
  role?: string
  tg_id?: string | null
  password?: string
}
