import type { WorkflowStatus } from '../../api/influencers'

const STATUS_LABELS: Record<WorkflowStatus, string> = {
  new: 'New',
  shortlisted: 'Shortlisted',
  contacted: 'Contacted',
  negotiating: 'Negotiating',
  product_sent: 'Product Sent',
  content_creating: 'Content Creating',
  published: 'Published',
  completed: 'Completed',
  rejected: 'Rejected',
}

const STATUS_STYLES: Record<WorkflowStatus, string> = {
  new: 'bg-slate-100 text-slate-700 ring-slate-200',
  shortlisted: 'bg-blue-50 text-blue-700 ring-blue-200',
  contacted: 'bg-cyan-50 text-cyan-700 ring-cyan-200',
  negotiating: 'bg-amber-50 text-amber-800 ring-amber-200',
  product_sent: 'bg-violet-50 text-violet-700 ring-violet-200',
  content_creating: 'bg-fuchsia-50 text-fuchsia-700 ring-fuchsia-200',
  published: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  completed: 'bg-green-50 text-green-800 ring-green-200',
  rejected: 'bg-rose-50 text-rose-700 ring-rose-200',
}

interface StatusBadgeProps {
  status: WorkflowStatus
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex whitespace-nowrap rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${STATUS_STYLES[status]}`}
    >
      {STATUS_LABELS[status]}
    </span>
  )
}

