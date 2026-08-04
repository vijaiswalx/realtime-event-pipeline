# Schema — `add_to_cart`

**Topic:** `events.add_to_cart` · **Key:** `user_id`

| Field | Type | Required |
|-------|------|----------|
| `event_id` | string (UUID) | yes |
| `event_type` | string (`add_to_cart`) | yes |
| `user_id` | string | yes |
| `session_id` | string | yes |
| `product_id` | string | yes |
| `category` | string | yes |
| `quantity` | integer ≥ 1 | yes |
| `unit_price` | number | yes |
| `ts` | ISO-8601 UTC | yes |
