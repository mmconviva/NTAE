# NTAE
Notification Throttling &amp; Aggregation Engine

Merchants on Shopify receive notifications when events occur (orders created, products updated, refunds issued, etc).
However, merchants complain that they're getting too many individual notifications.

Shopify wants to build a system that:

* Deduplicates notifications

* Aggregates notifications within a time window

* Enforces a rate limit

* Ensures message ordering

* Handles invalid inputs gracefully

* Your task is to simulate the core logic.

🧩 Problem Statement

You are given a list of incoming notification events.
Each event looks like:
```
{
  "id":       "n182",
  "shop_id":  "S1001",
  "type":     "order_created" | "order_updated" | "refund_issued" | "product_updated",
  "timestamp": 1731028300    # UNIX seconds
}
```
💥 But there are complications:

Events may arrive out of order

Events may have duplicate IDs

Some events may be missing fields

Merchants should receive at most N notifications per minute

Notifications must be aggregated by type within each minute

🎯 Your Task

Implement:

def process_notifications(events, max_per_minute=4):
    ...


The function must return a dictionary:
```
{
  "cleaned_events": [...],          # sorted, deduplicated, validated
  "batches": [ [...], [...], ... ], # per-minute rate-limited chunks
  "aggregated": [ {...}, ... ],      # type counts per batch
  "invalid": [...],                 # invalid events
}
```
🔍 Requirements
1. Remove invalid events

Invalid if:

Missing id

Missing shop_id

Missing type

Timestamp missing or negative

Store invalid events in "invalid".

2. Deduplicate

If events have the same id, keep the one with the latest timestamp.

3. Sort by timestamp

After validation + dedup:

ascending order by timestamp

4. Rate-limit into batches

Each batch represents a minute window (60 seconds).

Rules:

A batch may contain up to max_per_minute events

Once full, start a new batch

Every batch must maintain timestamp ordering

5. Aggregate inside each batch

For each batch, create:
```
{
  "order_created": count,
  "order_updated": count,
  "refund_issued": count,
  "product_updated": count
}
```

Only include types that appear.

⭐ Example Input
```
events = [
    {"id": "A", "shop_id": "S1", "type": "order_created", "timestamp": 100},
    {"id": "B", "shop_id": "S1", "type": "product_updated", "timestamp": 95},
    {"id": "A", "shop_id": "S1", "type": "order_created", "timestamp": 105}, # duplicate A
    {"id": "X", "shop_id": "S1", "type": "refund_issued",  "timestamp": -10}, # invalid
    {"id": "C", "shop_id": "S1", "type": "order_updated"},                    # invalid
    {"id": "D", "shop_id": "S1", "type": "order_created", "timestamp": 101},
    {"id": "E", "shop_id": "S1", "type": "refund_issued",  "timestamp": 102}
]
```

🧠 Expected Behavior (Interviewer Style)
✔ Step 1: Validation

* Drop "X" and "C".

✔ Step 2: Deduplication

* Remove the older "A"(100)
* Keep "A"(105).

✔ Step 3: Sort

* Sorted events by timestamp:

 - B(95)
 - D(101)
 - E(102)
 - A(105)

✔ Step 4: Rate-limit (max_per_minute = 2)
- Batch 1: [B, D]
- Batch 2: [E, A]

✔ Step 5: Aggregation

- Batch 1:

{
  "product_updated": 1,
  "order_created": 1
}


- Batch 2:

{
  "refund_issued": 1,
  "order_created": 1
}

📦 Final Output Structure
```
{
  "cleaned_events": [...],
  "batches": [
       [...],  # batch 1
       [...],  # batch 2
  ],
  "aggregated": [
       {...},  # aggregation for batch 1
       {...},  # aggregation for batch 2
  ],
  "invalid": [...]
}
```
