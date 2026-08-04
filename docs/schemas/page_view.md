# Schema — `page_view`

**Topic:** `events.page_view` · **Key:** `user_id`

| Field | Type | Required |
|-------|------|----------|
| `event_id` | string (UUID) | yes |
| `event_type` | string (`page_view`) | yes |
| `user_id` | string | yes |
| `session_id` | string | yes |
| `product_id` | string | yes |
| `category` | string | yes |
| `ts` | ISO-8601 UTC | yes |
| `page` | string | yes |
