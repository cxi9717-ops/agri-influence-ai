export type SocialPlatform = 'youtube' | 'instagram' | 'facebook' | 'tiktok'

export type WorkflowStatus =
  | 'new'
  | 'shortlisted'
  | 'contacted'
  | 'negotiating'
  | 'product_sent'
  | 'content_creating'
  | 'published'
  | 'completed'
  | 'rejected'

export interface InfluencerPlatform {
  id: number
  influencer_id: number
  platform: SocialPlatform
  profile_url: string
  handle: string
  followers: number | null
  average_views: number | null
  engagement_rate: string | null
  created_at: string
  updated_at: string
}

export interface LookupValue {
  id: number
  name: string
  slug: string
}

export interface Influencer {
  id: number
  name: string
  email: string | null
  country_code: string
  region: string | null
  language_code: string
  notes: string | null
  farm_size: string | null
  farm_size_unit: 'acres' | 'hectares' | null
  workflow_status: WorkflowStatus
  created_at: string
  updated_at: string
  platforms: InfluencerPlatform[]
  farm_types: LookupValue[]
  crops: LookupValue[]
  tractor_brands: LookupValue[]
  content_categories: LookupValue[]
}

export interface InfluencerFilters {
  search?: string
  platform?: SocialPlatform
  country?: string
  region?: string
  crop?: string
  category?: string
  min_followers?: string
  max_followers?: string
  status?: WorkflowStatus
}

export interface InfluencerUpdate {
  name: string
  email: string | null
  country_code: string
  region: string | null
  language_code: string
  notes: string | null
  farm_size: string | null
  farm_size_unit: 'acres' | 'hectares' | null
  workflow_status: WorkflowStatus
}

async function parseApiError(response: Response, fallback: string): Promise<Error> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string') {
      return new Error(body.detail)
    }
  } catch {
    // Use the status-based fallback when the response does not contain JSON.
  }
  return new Error(`${fallback} (${response.status})`)
}

export function influencerFiltersToSearchParams(
  filters: InfluencerFilters,
): URLSearchParams {
  const searchParams = new URLSearchParams()

  Object.entries(filters).forEach(([key, value]) => {
    const normalized = value?.trim()
    if (normalized) {
      searchParams.set(key, normalized)
    }
  })

  return searchParams
}

export async function fetchInfluencers(
  filters: InfluencerFilters,
  signal?: AbortSignal,
): Promise<Influencer[]> {
  const searchParams = influencerFiltersToSearchParams(filters)
  const query = searchParams.toString()
  const response = await fetch(`/api/influencers${query ? `?${query}` : ''}`, {
    headers: { Accept: 'application/json' },
    signal,
  })

  if (!response.ok) {
    throw new Error(`Unable to load influencers (${response.status})`)
  }

  return (await response.json()) as Influencer[]
}

export async function fetchInfluencer(
  influencerId: number,
  signal?: AbortSignal,
): Promise<Influencer> {
  const response = await fetch(`/api/influencers/${influencerId}`, {
    headers: { Accept: 'application/json' },
    signal,
  })

  if (!response.ok) {
    throw await parseApiError(response, 'Unable to load influencer')
  }

  return (await response.json()) as Influencer
}

export async function updateInfluencer(
  influencerId: number,
  data: InfluencerUpdate,
): Promise<Influencer> {
  const response = await fetch(`/api/influencers/${influencerId}`, {
    method: 'PUT',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })

  if (!response.ok) {
    throw await parseApiError(response, 'Unable to update influencer')
  }

  return (await response.json()) as Influencer
}
