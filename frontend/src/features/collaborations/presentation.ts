import type {
  CollaborationStatus,
  CollaborationType,
} from '../../api/collaborations'

export const COLLABORATION_STATUS_LABELS: Record<CollaborationStatus, string> = {
  shortlisted: 'Shortlisted',
  contacted: 'Contacted',
  negotiating: 'Negotiating',
  product_sent: 'Product Sent',
  content_creating: 'Content Creating',
  published: 'Published',
  completed: 'Completed',
  rejected: 'Rejected',
}

export const COLLABORATION_TYPE_LABELS: Record<CollaborationType, string> = {
  product_review: 'Product Review',
  sponsored_post: 'Sponsored Post',
  product_seeding: 'Product Seeding',
  video_collaboration: 'Video Collaboration',
  event_demo_day: 'Event / Demo Day',
  affiliate_lead_generation: 'Affiliate / Lead Generation',
  other: 'Other',
}

export const collaborationStatuses = Object.keys(
  COLLABORATION_STATUS_LABELS,
) as CollaborationStatus[]

export const collaborationTypes = Object.keys(
  COLLABORATION_TYPE_LABELS,
) as CollaborationType[]
