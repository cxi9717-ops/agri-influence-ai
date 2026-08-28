import { useCallback, useEffect, useState } from 'react'
import {
  fetchInfluencers,
  type Influencer,
  type InfluencerFilters,
} from '../../api/influencers'

interface InfluencerQueryState {
  data: Influencer[]
  error: string | null
  isLoading: boolean
  reload: () => void
}

export function useInfluencers(filters: InfluencerFilters): InfluencerQueryState {
  const [data, setData] = useState<Influencer[]>([])
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [requestVersion, setRequestVersion] = useState(0)

  const reload = useCallback(() => {
    setRequestVersion((version) => version + 1)
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    async function loadInfluencers() {
      setIsLoading(true)
      setError(null)

      try {
        const influencers = await fetchInfluencers(filters, controller.signal)
        setData(influencers)
      } catch (requestError) {
        if (requestError instanceof DOMException && requestError.name === 'AbortError') {
          return
        }
        setError(
          requestError instanceof Error
            ? requestError.message
            : 'Unable to load influencers',
        )
      } finally {
        if (!controller.signal.aborted) {
          setIsLoading(false)
        }
      }
    }

    void loadInfluencers()
    return () => controller.abort()
  }, [filters, requestVersion])

  return { data, error, isLoading, reload }
}
