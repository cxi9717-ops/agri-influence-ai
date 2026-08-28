import type { ReactNode } from 'react'

export function CollaborationDialog({
  title,
  description,
  children,
}: {
  title: string
  description: string
  children: ReactNode
}) {
  return (
    <div className="fixed inset-0 z-40 flex items-start justify-center overflow-y-auto bg-slate-950/45 px-4 py-8" role="dialog" aria-modal="true" aria-labelledby="collaboration-dialog-title">
      <div className="w-full max-w-2xl rounded-2xl bg-white p-6 shadow-2xl sm:p-7">
        <p className="text-sm font-medium text-emerald-700">Collaboration workflow</p>
        <h2 id="collaboration-dialog-title" className="mt-1 text-2xl font-semibold text-slate-950">{title}</h2>
        <p className="mt-2 text-sm leading-6 text-slate-500">{description}</p>
        <div className="mt-6">{children}</div>
      </div>
    </div>
  )
}
