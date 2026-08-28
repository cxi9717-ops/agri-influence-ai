export type CampaignObjective =
  | 'brand_awareness'
  | 'product_review'
  | 'lead_generation'
  | 'product_launch'
  | 'dealer_promotion'
export type CampaignStatus = 'draft' | 'planning' | 'active' | 'completed' | 'archived'
export type SocialPlatform = 'youtube' | 'instagram' | 'facebook' | 'tiktok'

export interface CampaignLookup {
  id: number
  name: string
  slug: string
}

export interface Campaign {
  id: number
  name: string
  product: string
  description: string | null
  objective: CampaignObjective
  preferred_min_followers: number | null
  preferred_max_followers: number | null
  start_date: string | null
  end_date: string | null
  budget_amount: string | null
  budget_currency: string | null
  status: CampaignStatus
  created_at: string
  updated_at: string
  target_countries: Array<{ country_code: string }>
  target_regions: Array<{ country_code: string; region: string }>
  target_crops: CampaignLookup[]
  target_platforms: Array<{ platform: SocialPlatform }>
  target_content_categories: CampaignLookup[]
}

export interface CampaignPayload {
  name: string
  product: string
  description: string | null
  objective: CampaignObjective
  preferred_min_followers: number | null
  preferred_max_followers: number | null
  start_date: string | null
  end_date: string | null
  budget_amount: string | null
  budget_currency: string | null
  status: CampaignStatus
  target_countries: string[]
  target_regions: Array<{ country_code: string; region: string }>
  target_crop_ids: number[]
  target_platforms: SocialPlatform[]
  target_content_category_ids: number[]
}

export interface ScoreDimension {
  score: number
  maximum_score: number
  reasons: string[]
}

export interface MatchScoreBreakdown {
  crop: ScoreDimension
  content_category: ScoreDimension
  platform: ScoreDimension
  follower_range: ScoreDimension
  engagement: ScoreDimension
  profile_completeness: ScoreDimension
}

export interface RecommendationPlatform {
  id: number
  platform: SocialPlatform
  profile_url: string
  handle: string
  followers: number | null
  average_views: number | null
  engagement_rate: string | null
  updated_at: string
}

export interface CampaignRecommendation {
  influencer_id: number
  name: string
  country: string
  region: string | null
  platforms: RecommendationPlatform[]
  total_score: number
  scoring_version: 'v1'
  breakdown: MatchScoreBreakdown
  match_reasons: string[]
}

interface ValidationIssue {
  loc?: Array<string | number>
  msg?: string
}

function validationMessage(detail: ValidationIssue[]): string {
  const messages = detail
    .filter((issue) => typeof issue.msg === 'string')
    .map((issue) => {
      const field = issue.loc
        ?.filter((part) => part !== 'body')
        .map(String)
        .join(' → ')
      return field ? `${field}: ${issue.msg}` : issue.msg
    })

  return messages.length > 0
    ? messages.join(' ')
    : 'The campaign contains invalid values. Please review the form.'
}

async function errorFor(response: Response, fallback: string): Promise<Error> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string') return new Error(body.detail)
    if (Array.isArray(body.detail)) {
      return new Error(validationMessage(body.detail as ValidationIssue[]))
    }
  } catch {
    // Use the status-aware fallback when the response is not JSON.
  }
  return new Error(`${fallback} (${response.status})`)
}

async function getJson<T>(url: string, fallback: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(url, { headers: { Accept: 'application/json' }, signal })
  if (!response.ok) throw await errorFor(response, fallback)
  return (await response.json()) as T
}

export function fetchCampaigns(signal?: AbortSignal): Promise<Campaign[]> {
  return getJson('/api/campaigns', 'Unable to load campaigns', signal)
}

export function fetchCampaign(id: number, signal?: AbortSignal): Promise<Campaign> {
  return getJson(`/api/campaigns/${id}`, 'Unable to load campaign', signal)
}

export function fetchCampaignRecommendations(
  campaignId: number,
  signal?: AbortSignal,
): Promise<CampaignRecommendation[]> {
  return getJson(
    `/api/campaigns/${campaignId}/recommendations`,
    'Unable to load recommended influencers',
    signal,
  )
}

export function fetchCrops(signal?: AbortSignal): Promise<CampaignLookup[]> {
  return getJson('/api/lookups/crops', 'Unable to load crops', signal)
}

export function fetchContentCategories(signal?: AbortSignal): Promise<CampaignLookup[]> {
  return getJson(
    '/api/lookups/content-categories',
    'Unable to load content categories',
    signal,
  )
}

export async function saveCampaign(
  id: number | null,
  payload: CampaignPayload,
): Promise<Campaign> {
  const response = await fetch(id === null ? '/api/campaigns' : `/api/campaigns/${id}`, {
    method: id === null ? 'POST' : 'PUT',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) throw await errorFor(response, 'Unable to save campaign')
  return (await response.json()) as Campaign
}
