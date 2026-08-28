import { useCallback, useEffect, useState } from 'react'
import { fetchInfluencer, type Influencer } from '../../api/influencers'

export function useInfluencer(influencerId: number | null) {
  const [data, setData] = useState<Influencer | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [requestVersion, setRequestVersion] = useState(0)

  const reload = useCallback(() => {
    setRequestVersion((version) => version + 1)
  }, [])

  useEffect(() => {
    if (influencerId === null) {
      return
    }

    const currentInfluencerId = influencerId
    const controller = new AbortController()

    async function loadInfluencer() {
      setIsLoading(true)
      setError(null)
      try {
        setData(await fetchInfluencer(currentInfluencerId, controller.signal))
      } catch (requestError) {
        if (requestError instanceof DOMException && requestError.name === 'AbortError') {
          return
        }
        setError(
          requestError instanceof Error
            ? requestError.message
            : 'Unable to load influencer',
        )
      } finally {
        if (!controller.signal.aborted) {
          setIsLoading(false)
        }
      }
    }

    void loadInfluencer()
    return () => controller.abort()
  }, [influencerId, requestVersion])

  return { data, error, isLoading, reload, setData }
}
