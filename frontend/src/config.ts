/** URL Nextcloud с хоста браузера (не docker-DNS). */
export function nextcloudUrl(): string {
  return import.meta.env.VITE_NEXTCLOUD_URL || 'http://localhost:8080'
}
