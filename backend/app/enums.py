from enum import StrEnum


class InfluencerWorkflowStatus(StrEnum):
    NEW = "new"
    SHORTLISTED = "shortlisted"
    CONTACTED = "contacted"
    NEGOTIATING = "negotiating"
    PRODUCT_SENT = "product_sent"
    CONTENT_CREATING = "content_creating"
    PUBLISHED = "published"
    COMPLETED = "completed"
    REJECTED = "rejected"


class SocialPlatform(StrEnum):
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TIKTOK = "tiktok"


class FarmSizeUnit(StrEnum):
    ACRES = "acres"
    HECTARES = "hectares"


class CampaignObjective(StrEnum):
    BRAND_AWARENESS = "brand_awareness"
    PRODUCT_REVIEW = "product_review"
    LEAD_GENERATION = "lead_generation"
    PRODUCT_LAUNCH = "product_launch"
    DEALER_PROMOTION = "dealer_promotion"


class CampaignStatus(StrEnum):
    DRAFT = "draft"
    PLANNING = "planning"
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"
