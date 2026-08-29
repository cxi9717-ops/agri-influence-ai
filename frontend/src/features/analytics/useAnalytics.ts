import { useCallback, useEffect, useState } from 'react'
import {
  fetchAnalyticsOverview,
  fetchRecommendationAnalytics,
  type AnalyticsOverview,
  type RecommendationAnalytics,
} from '../../api/analytics'

interface AnalyticsState {
  overview: AnalyticsOverview | null
  recommendations: RecommendationAnalytics | null
  error: string | null
  loading: boolean
}

export function useAnalytics() {
  const [state, setState] = useState<AnalyticsState>({
    overview: null,
    recommendations: null,
    error: null,
    loading: true,
  })
  const [version, setVersion] = useState(0)

  const retry = useCallback(() => {
    setState((current) => ({ ...current, error: null, loading: true }))
    setVersion((value) => value + 1)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.all([
      fetchAnalyticsOverview(controller.signal),
      fetchRecommendationAnalytics(controller.signal),
    ])
      .then(([overview, recommendations]) => {
        setState({ overview, recommendations, error: null, loading: false })
      })
      .catch((reason: unknown) => {
        if (!(reason instanceof DOMException && reason.name === 'AbortError')) {
          setState({
            overview: null,
            recommendations: null,
            error: reason instanceof Error ? reason.message : 'Unable to load analytics',
            loading: false,
          })
        }
      })
    return () => controller.abort()
  }, [version])

  return { ...state, retry }
}
