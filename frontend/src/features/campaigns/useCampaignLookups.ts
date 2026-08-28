import { useCallback, useEffect, useState } from 'react'
import {
  fetchContentCategories,
  fetchCrops,
  type CampaignLookup,
} from '../../api/campaigns'

export function useCampaignLookups() {
  const [crops, setCrops] = useState<CampaignLookup[]>([])
  const [categories, setCategories] = useState<CampaignLookup[]>([])
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setLoading] = useState(true)
  const [version, setVersion] = useState(0)

  const retry = useCallback(() => {
    setLoading(true)
    setError(null)
    setVersion((value) => value + 1)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.all([
      fetchCrops(controller.signal),
      fetchContentCategories(controller.signal),
    ])
      .then(([cropValues, categoryValues]) => {
        setCrops(cropValues)
        setCategories(categoryValues)
      })
      .catch((reason: unknown) => {
        if (!(reason instanceof DOMException && reason.name === 'AbortError')) {
          setError(reason instanceof Error ? reason.message : 'Unable to load targeting options')
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [version])

  return { crops, categories, error, isLoading, retry }
}
