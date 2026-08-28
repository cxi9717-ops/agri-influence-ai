export type CollaborationStatus =
  | 'shortlisted'
  | 'contacted'
  | 'negotiating'
  | 'product_sent'
  | 'content_creating'
  | 'published'
  | 'completed'
  | 'rejected'

export type CollaborationType =
  | 'product_review'
  | 'sponsored_post'
  | 'product_seeding'
  | 'video_collaboration'
  | 'event_demo_day'
  | 'affiliate_lead_generation'
  | 'other'

export interface Collaboration {
  id: number
  campaign_id: number
  influencer_id: number
  collaboration_type: CollaborationType
  status: CollaborationStatus
  agreed_cost: string | null
  currency: string | null
  product_sample: string | null
  start_date: string | null
  deadline: string | null
  notes: string | null
  match_score_at_selection: string | null
  match_score_version_at_selection: string | null
  created_at: string
  updated_at: string
}

export interface CollaborationCreate {
  campaign_id: number
  influencer_id: number
  collaboration_type: CollaborationType
  status: CollaborationStatus
  agreed_cost: string | null
  currency: string | null
  deadline: string | null
  notes: string | null
  capture_match_score: boolean
}

export interface CollaborationUpdate {
  collaboration_type: CollaborationType
  status: CollaborationStatus
  agreed_cost: string | null
  currency: string | null
  deadline: string | null
  notes: string | null
}

export interface CollaborationFilters {
  campaign_id?: number
  status?: CollaborationStatus
}

interface ValidationIssue {
  loc?: Array<string | number>
  msg?: string
}

async function apiError(response: Response, fallback: string): Promise<Error> {
  try {
    const body = (await response.json()) as { detail?: unknown }
    if (typeof body.detail === 'string') return new Error(body.detail)
    if (Array.isArray(body.detail)) {
      const messages = (body.detail as ValidationIssue[])
        .filter((issue) => issue.msg)
        .map((issue) => {
          const field = issue.loc?.filter((part) => part !== 'body').join(' → ')
          return field ? `${field}: ${issue.msg}` : issue.msg
        })
      if (messages.length > 0) return new Error(messages.join(' '))
    }
  } catch {
    // Fall through to a status-aware message for non-JSON responses.
  }
  return new Error(`${fallback} (${response.status})`)
}

export async function fetchCollaborations(
  filters: CollaborationFilters = {},
  signal?: AbortSignal,
): Promise<Collaboration[]> {
  const params = new URLSearchParams()
  if (filters.campaign_id) params.set('campaign_id', String(filters.campaign_id))
  if (filters.status) params.set('status', filters.status)
  const query = params.toString()
  const response = await fetch(`/api/collaborations${query ? `?${query}` : ''}`, {
    headers: { Accept: 'application/json' },
    signal,
  })
  if (!response.ok) throw await apiError(response, 'Unable to load collaborations')
  return (await response.json()) as Collaboration[]
}

export async function createCollaboration(
  payload: CollaborationCreate,
): Promise<Collaboration> {
  const response = await fetch('/api/collaborations', {
    method: 'POST',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) throw await apiError(response, 'Unable to create collaboration')
  return (await response.json()) as Collaboration
}

export async function updateCollaboration(
  id: number,
  payload: CollaborationUpdate,
): Promise<Collaboration> {
  const response = await fetch(`/api/collaborations/${id}`, {
    method: 'PUT',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) throw await apiError(response, 'Unable to update collaboration')
  return (await response.json()) as Collaboration
}

export async function deleteCollaboration(id: number): Promise<void> {
  const response = await fetch(`/api/collaborations/${id}`, { method: 'DELETE' })
  if (!response.ok) throw await apiError(response, 'Unable to delete collaboration')
}
