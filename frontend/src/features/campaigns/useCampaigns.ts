import { useCallback, useEffect, useState } from 'react'
import { fetchCampaigns, type Campaign } from '../../api/campaigns'

export function useCampaigns() {
  const [data, setData] = useState<Campaign[]>([])
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setLoading] = useState(true)
  const [version, setVersion] = useState(0)

  const reload = useCallback(() => {
    setLoading(true)
    setError(null)
    setVersion((value) => value + 1)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    fetchCampaigns(controller.signal)
      .then(setData)
      .catch((reason: unknown) => {
        if (!(reason instanceof DOMException && reason.name === 'AbortError')) {
          setError(reason instanceof Error ? reason.message : 'Unable to load campaigns')
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [version])

  return { data, error, isLoading, reload }
}
