interface PageStateProps {
  title: string
  description: string
  actionLabel?: string
  onAction?: () => void
}

export function PageState({
  title,
  description,
  actionLabel,
  onAction,
}: PageStateProps) {
  return (
    <div className="flex min-h-80 flex-col items-center justify-center rounded-xl border border-slate-200 bg-white px-6 text-center shadow-sm">
      <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-full bg-slate-100 text-lg text-slate-500">
        ···
      </div>
      <h2 className="text-base font-semibold text-slate-900">{title}</h2>
      <p className="mt-2 max-w-md text-sm leading-6 text-slate-500">{description}</p>
      {actionLabel && onAction ? (
        <button
          type="button"
          onClick={onAction}
          className="mt-5 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-slate-700 focus:outline-none focus:ring-2 focus:ring-slate-400 focus:ring-offset-2"
        >
          {actionLabel}
        </button>
      ) : null}
    </div>
  )
}

export function LoadingState() {
  return (
    <div
      className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
      aria-label="Loading influencers"
    >
      <div className="border-b border-slate-200 px-6 py-4">
        <div className="h-4 w-36 animate-pulse rounded bg-slate-200" />
      </div>
      <div className="divide-y divide-slate-100">
        {Array.from({ length: 6 }, (_, index) => (
          <div key={index} className="grid grid-cols-4 gap-6 px-6 py-5">
            <div className="h-4 animate-pulse rounded bg-slate-200" />
            <div className="h-4 animate-pulse rounded bg-slate-100" />
            <div className="h-4 animate-pulse rounded bg-slate-100" />
            <div className="h-4 animate-pulse rounded bg-slate-100" />
          </div>
        ))}
      </div>
    </div>
  )
}

