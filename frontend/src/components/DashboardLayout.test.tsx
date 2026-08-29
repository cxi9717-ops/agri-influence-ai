import { render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { expect, it } from 'vitest'
import { DashboardLayout } from './DashboardLayout'

it('provides keyboard-accessible mobile navigation for every major route', () => {
  render(
    <MemoryRouter initialEntries={['/analytics']}>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route path="/analytics" element={<p>Analytics content</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  )

  const navigation = screen.getByRole('navigation', { name: 'Mobile primary navigation' })
  for (const label of ['Influencers', 'Campaigns', 'Collaborations', 'Analytics']) {
    expect(within(navigation).getByRole('link', { name: label })).toBeInTheDocument()
  }
  expect(within(navigation).getByRole('link', { name: 'Analytics' })).toHaveAttribute('aria-current', 'page')
})
