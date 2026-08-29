import { useState } from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it } from 'vitest'
import { CollaborationDialog } from './CollaborationDialog'

function DialogHarness() {
  const [open, setOpen] = useState(false)
  return (
    <>
      <button type="button" onClick={() => setOpen(true)}>Open collaboration</button>
      {open ? (
        <CollaborationDialog
          title="Start collaboration"
          description="Create a partnership record."
          onClose={() => setOpen(false)}
        >
          <button type="button">First dialog action</button>
        </CollaborationDialog>
      ) : null}
    </>
  )
}

it('moves focus into the dialog, closes on Escape, and restores focus', async () => {
  const user = userEvent.setup()
  render(<DialogHarness />)
  const trigger = screen.getByRole('button', { name: 'Open collaboration' })

  await user.click(trigger)

  const dialog = screen.getByRole('dialog', { name: 'Start collaboration' })
  expect(dialog).toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'First dialog action' })).toHaveFocus()

  await user.keyboard('{Escape}')

  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  expect(trigger).toHaveFocus()
})
