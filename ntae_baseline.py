# input
# events = [
#     {"id": "A", "shop_id": "S1", "type": "order_created", "timestamp": 100},
#     {"id": "B", "shop_id": "S1", "type": "product_updated", "timestamp": 95},
#     {"id": "A", "shop_id": "S1", "type": "order_created", "timestamp": 105}, # duplicate A
#     {"id": "X", "shop_id": "S1", "type": "refund_issued",  "timestamp": -10}, # invalid
#     {"id": "C", "shop_id": "S1", "type": "order_updated"},                    # invalid
#     {"id": "D", "shop_id": "S1", "type": "order_created", "timestamp": 101},
#     {"id": "E", "shop_id": "S1", "type": "refund_issued",  "timestamp": 102}
# ]

# Expected output
# {
#   "cleaned_events": [...],
#   "batches": [
#        [...],  # batch 1
#        [...],  # batch 2
#   ],
#   "aggregated": [
#        {...},  # aggregation for batch 1
#        {...},  # aggregation for batch 2
#   ],
#   "invalid": [...]
# }

# FR:
# Filter Invalid:
# - Missing id
# - Missing shop_id
# - Missing type
# - Timestamp missing or negative

# Deduplicate
# - same id, keep the one with the latest timestamp.
# - Sort by timestamp
# Order
# - ascending order by timestamp

# Rate-limit into batches
# Each batch represents a minute window (60 seconds).
# Rules:
# - A batch may contain up to max_per_minute events
# - Once full, start a new batch
# - Every batch must maintain timestamp ordering

# Aggregate inside each batch



from math import ceil
from operator import ge
import pandas as pd
import numpy as np 

from pydantic import BaseModel, Field 
from typing import Any, Optional

from pprint import pprint
import json

from sqlalchemy import asc, false, true





class pyd_events(BaseModel):
    id: str
    shop_id: str 
    type: str
    timestamp: int = Field(..., ge=0)  

events = [
    {"id": "A", "shop_id": "S1", "type": "order_created", "timestamp": 100},
    {"id": "B", "shop_id": "S1", "type": "product_updated", "timestamp": 95},
    {"id": "A", "shop_id": "S1", "type": "order_created", "timestamp": 105}, # duplicate A
    {"id": "X", "shop_id": "S1", "type": "refund_issued",  "timestamp": -10}, # invalid
    {"id": "C", "shop_id": "S1", "type": "order_updated"},                    # invalid
    {"id": "D", "shop_id": "S1", "type": "order_created", "timestamp": 101},
    {"id": "E", "shop_id": "S1", "type": "refund_issued",  "timestamp": 102},
    {"id": "F", "shop_id": "S1", "type": "order_created", "timestamp": 105}, 
    {"id": "G", "shop_id": "S1", "type": "refund_issued",  "timestamp": -10}, # invalid
    {"id": "H", "shop_id": "S1", "type": "order_updated"},                    # invalid
    {"id": "J", "shop_id": "S1", "type": "order_created", "timestamp": 101},
    {"id": "K", "shop_id": "S1", "type": "refund_issued",  "timestamp": 102}
]


def process_notifications(events, max_per_minute=4):

    events_df = pd.DataFrame(events)
    events_df_pyd = []
    invalid_df_pyd = []

    for idx,rows in events_df.iterrows(): 
        row_dict = rows.to_dict()
        try:
            
            events_df_pyd.append(pyd_events(**row_dict))
            # print(f"✅ Row {idx}: Valid - {row_dict['id']}")
        except Exception as e:
            # # print(pyd_events(**rows.to_dict()))
            # print(f"❌ Row {idx} validation error:")
            # print(f"   Data: {row_dict}")
            # print(f"   Error: {e}\n")
            invalid_df_pyd.append(row_dict)
            continue

    events_df_pyd = pd.DataFrame([row.model_dump() for row in events_df_pyd])
    invalid_df_pyd = pd.DataFrame(invalid_df_pyd)


    # pprint(events_df)
    # pprint(events_df_pyd)
    # pprint(invalid_df_pyd)

    events_df_pyd = events_df_pyd.sort_values('timestamp').groupby('id').tail(1)

    # pprint(events_df_pyd)

    # Rate limiting
    batch = []
    batch_aggr = []
    
    num_batch = int(ceil(len(events_df_pyd)/max_per_minute))
    # print(num_batch)
    s = 0 
    e = max_per_minute
    for i in range(num_batch):
        batch.append([events_df_pyd.iloc[s:e]])
        df = pd.DataFrame(events_df_pyd.iloc[s:e])
        
        batch_aggr.append(df.groupby(['type'])['type'].count().to_dict())
        s += max_per_minute    
        e += max_per_minute

    # print('Prinitng batch')
    # pprint(batch)
    # pprint(batch_aggr)

    return {
        'clean_events':events_df_pyd,
        'batches': batch,
        "aggregated": batch_aggr,
        "invalid": invalid_df_pyd

    }

    # Aggregation

pprint(process_notifications(events, max_per_minute=4),sort_dicts=False)


# def process_notifications(events, max_per_minute=4):