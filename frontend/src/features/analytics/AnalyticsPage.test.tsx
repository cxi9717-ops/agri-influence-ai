import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { jsonResponse } from '../../test/http'
import { AnalyticsPage } from './AnalyticsPage'

const overview = {
  summary: {
    total_influencers: 25,
    total_campaigns: 2,
    active_campaigns: 1,
    total_collaborations: 3,
    active_collaborations: 2,
    completed_collaborations: 1,
  },
  influencers_by_platform: [{ key: 'youtube', label: 'Youtube', count: 0 }],
  influencers_by_workflow_status: [{ key: 'new', label: 'New', count: 0 }],
  campaigns_by_status: [{ key: 'active', label: 'Active', count: 1 }],
  collaborations_by_status: [{ key: 'completed', label: 'Completed', count: 1 }],
  platform_counting_note: 'Distinct influencers per platform.',
  active_collaboration_statuses: ['shortlisted'],
}

const emptyRecommendations = {
  campaign_scope: 'active',
  scoring_version: 'v1',
  eligible_recommendation_count: 0,
  average_match_score: null,
  top_recommendations: [],
  top_campaigns: [],
  score_semantics: {
    current_match_score: 'Calculated dynamically from current data.',
    historical_selection_score: 'Historical snapshots are excluded.',
  },
}

describe('AnalyticsPage', () => {
  beforeEach(() => vi.unstubAllGlobals())

  it('shows loading and a neutral state for a null recommendation average', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn()
        .mockResolvedValueOnce(jsonResponse(overview))
        .mockResolvedValueOnce(jsonResponse(emptyRecommendations)),
    )

    render(<MemoryRouter><AnalyticsPage /></MemoryRouter>)

    expect(screen.getByLabelText('Loading analytics')).toBeInTheDocument()
    expect(await screen.findByText('No eligible recommendations available')).toBeInTheDocument()
    expect(screen.getByText('Not available')).toBeInTheDocument()
    expect(screen.queryByText('0.00 / 100')).not.toBeInTheDocument()
    expect(screen.getAllByText('0')).not.toHaveLength(0)
  })

  it('shows an error and retries both analytics requests', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(jsonResponse({ detail: 'Analytics unavailable' }, 503))
      .mockResolvedValueOnce(jsonResponse(emptyRecommendations))
      .mockResolvedValueOnce(jsonResponse(overview))
      .mockResolvedValueOnce(jsonResponse(emptyRecommendations))
    vi.stubGlobal('fetch', fetchMock)
    const user = userEvent.setup()

    render(<MemoryRouter><AnalyticsPage /></MemoryRouter>)

    expect(await screen.findByText('Analytics unavailable')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Retry' }))

    await waitFor(() => expect(screen.getByText('Total Influencers')).toBeInTheDocument())
    expect(fetchMock).toHaveBeenCalledTimes(4)
  })
})
