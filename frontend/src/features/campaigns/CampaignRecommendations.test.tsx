import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, expect, it, vi } from 'vitest'
import { jsonResponse } from '../../test/http'
import { CampaignRecommendations } from './CampaignRecommendations'

beforeEach(() => vi.unstubAllGlobals())

it('renders a Campaign–Influencer recommendation pair from the backend', async () => {
  const dimension = { score: 10, maximum_score: 10, reasons: ['Matched.'] }
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(jsonResponse([{
      influencer_id: 9,
      name: 'Demo Prairie Voice',
      country: 'US',
      region: 'Iowa',
      platforms: [],
      total_score: 87.5,
      scoring_version: 'v1',
      breakdown: {
        crop: dimension,
        content_category: { ...dimension, score: 20, maximum_score: 20 },
        platform: { ...dimension, score: 7.5, maximum_score: 15 },
        follower_range: { ...dimension, score: 30, maximum_score: 30 },
        engagement: { ...dimension, score: 15, maximum_score: 20 },
        profile_completeness: { ...dimension, score: 5, maximum_score: 5 },
      },
      match_reasons: ['Strong agricultural profile.'],
    }])),
  )

  render(
    <MemoryRouter>
      <CampaignRecommendations campaignId={4} campaignName="Spring Launch" />
    </MemoryRouter>,
  )

  expect(await screen.findByRole('link', { name: 'Demo Prairie Voice' })).toHaveAttribute('href', '/influencers/9')
  expect(screen.getByText('87.50')).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /start collaboration.*spring launch/i })).toBeInTheDocument()
})
