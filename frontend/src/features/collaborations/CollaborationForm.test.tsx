import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, expect, it, vi } from 'vitest'
import { CollaborationForm } from './CollaborationForm'

beforeEach(() => vi.unstubAllGlobals())

it('prevents submission when agreed cost has no currency', async () => {
  const fetchMock = vi.fn()
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()

  render(
    <CollaborationForm
      campaigns={[{ id: 1, name: 'Demo Campaign' }]}
      influencers={[{ id: 2, name: 'Demo Influencer' }]}
      onCancel={vi.fn()}
      onSaved={vi.fn()}
    />,
  )

  await user.type(screen.getByLabelText('Agreed cost'), '1500')
  await user.click(screen.getByRole('button', { name: 'Start collaboration' }))

  expect(screen.getByRole('alert')).toHaveTextContent('Agreed cost and currency must be provided together.')
  expect(fetchMock).not.toHaveBeenCalled()
})
