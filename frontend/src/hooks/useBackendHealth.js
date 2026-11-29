import { useState, useEffect, useCallback } from 'react'

export function useBackendHealth() {
  const [data, setData] = useState(null)
  const [status, setStatus] = useState('checking') // 'checking' | 'connected' | 'error'
  const [error, setError] = useState(null)
  const [lastChecked, setLastChecked] = useState(null)

  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

  const checkHealth = useCallback(async () => {
    setStatus('checking')
    setError(null)
    try {
      const response = await fetch(`${apiBaseUrl}/api/health/`, {
        headers: { 'Accept': 'application/json' }
      })
      if (!response.ok) {
        throw new Error(`Server responded with ${response.status}`)
      }
      const json = await response.json()
      setData(json)
      setStatus('connected')
      setLastChecked(new Date())
    } catch (err) {
      setError(err.message || 'Unable to connect to Django API')
      setStatus('error')
      setLastChecked(new Date())
    }
  }, [apiBaseUrl])

  useEffect(() => {
    checkHealth()
  }, [checkHealth])

  return {
    status,
    data,
    error,
    lastChecked,
    checkHealth,
    apiBaseUrl,
  }
}
