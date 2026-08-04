# Schema — `order`

**Topic:** `events.order` · **Key:** `user_id`

| Field | Type | Required |
|-------|------|----------|
| `event_id` | string (UUID) | yes |
| `event_type` | string (`order`) | yes |
| `user_id` | string | yes |
| `session_id` | string | yes |
| `order_id` | string | yes |
| `product_id` | string | yes |
| `category` | string | yes |
| `quantity` | integer ≥ 1 | yes |
| `amount` | number | yes |
| `currency` | string (`USD`) | yes |
| `ts` | ISO-8601 UTC | yes |
