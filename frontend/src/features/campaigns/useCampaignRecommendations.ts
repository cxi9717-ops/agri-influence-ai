import { useCallback, useEffect, useState } from 'react'
import {
  fetchCampaignRecommendations,
  type CampaignRecommendation,
} from '../../api/campaigns'

interface RecommendationState {
  campaignId: number
  data: CampaignRecommendation[]
  error: string | null
  isLoading: boolean
}

export function useCampaignRecommendations(campaignId: number) {
  const [state, setState] = useState<RecommendationState>({
    campaignId,
    data: [],
    error: null,
    isLoading: true,
  })
  const [version, setVersion] = useState(0)

  const retry = useCallback(() => {
    setState((current) => ({
      ...current,
      campaignId,
      error: null,
      isLoading: true,
    }))
    setVersion((value) => value + 1)
  }, [campaignId])

  useEffect(() => {
    const controller = new AbortController()

    fetchCampaignRecommendations(campaignId, controller.signal)
      .then((data) => {
        setState({ campaignId, data, error: null, isLoading: false })
      })
      .catch((reason: unknown) => {
        if (!(reason instanceof DOMException && reason.name === 'AbortError')) {
          setState({
            campaignId,
            data: [],
            error:
              reason instanceof Error
                ? reason.message
                : 'Unable to load recommended influencers',
            isLoading: false,
          })
        }
      })

    return () => controller.abort()
  }, [campaignId, version])

  if (state.campaignId !== campaignId) {
    return { data: [], error: null, isLoading: true, retry }
  }
  return { ...state, retry }
}
