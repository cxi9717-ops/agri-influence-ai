export interface AnalyticsBucket {
  key: string
  label: string
  count: number
}

export interface AnalyticsSummary {
  total_influencers: number
  total_campaigns: number
  active_campaigns: number
  total_collaborations: number
  active_collaborations: number
  completed_collaborations: number
}

export interface AnalyticsOverview {
  summary: AnalyticsSummary
  influencers_by_platform: AnalyticsBucket[]
  influencers_by_workflow_status: AnalyticsBucket[]
  campaigns_by_status: AnalyticsBucket[]
  collaborations_by_status: AnalyticsBucket[]
  platform_counting_note: string
  active_collaboration_statuses: string[]
}

export interface TopRecommendation {
  campaign_id: number
  campaign_name: string
  influencer_id: number
  influencer_name: string
  country: string
  region: string | null
  total_score: number
  scoring_version: 'v1'
}

export interface CampaignRecommendationAverage {
  campaign_id: number
  campaign_name: string
  eligible_influencer_count: number
  average_match_score: number
}

export interface RecommendationAnalytics {
  campaign_scope: 'active'
  scoring_version: 'v1'
  eligible_recommendation_count: number
  average_match_score: number | null
  top_recommendations: TopRecommendation[]
  top_campaigns: CampaignRecommendationAverage[]
  score_semantics: {
    current_match_score: string
    historical_selection_score: string
  }
}

async function getJson<T>(url: string, fallback: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(url, {
    headers: { Accept: 'application/json' },
    signal,
  })
  if (!response.ok) {
    try {
      const body = (await response.json()) as { detail?: unknown }
      if (typeof body.detail === 'string') throw new Error(body.detail)
    } catch (reason) {
      if (reason instanceof Error && reason.name === 'Error') throw reason
      // Use the status-aware fallback when the response is not valid JSON.
    }
    throw new Error(`${fallback} (${response.status})`)
  }
  return (await response.json()) as T
}

export function fetchAnalyticsOverview(signal?: AbortSignal): Promise<AnalyticsOverview> {
  return getJson('/api/analytics/overview', 'Unable to load analytics overview', signal)
}

export function fetchRecommendationAnalytics(
  signal?: AbortSignal,
): Promise<RecommendationAnalytics> {
  return getJson(
    '/api/analytics/recommendations?limit=5',
    'Unable to load recommendation analytics',
    signal,
  )
}
