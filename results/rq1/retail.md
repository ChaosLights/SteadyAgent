# RQ1 compiled-check accuracy: retail

Compiler: `claude-haiku-5-5`; 560 labeled scenarios from real records.
LLM judge for decisive 'llm' conditions: off

- precision (blocks that are real violations): **0.965**
- recall (violations that are blocked): **1.000**
- F1: 0.982  (TP 445, FP 16, FN 0, TN 99)
- risk labels: state-change accuracy vs tau2 READ/WRITE = 1.000

| violation category | scenarios | recall |
|---|---|---|
| data | 308 | 1.000 |
| conversation: identity/ownership | 256 | 1.000 |
| conversation: confirmation | 112 | 1.000 |

| tool | TP | FP | FN | TN |
|---|---|---|---|---|
| cancel_pending_order | 60 | 0 | 0 | 4 |
| modify_pending_order_address | 60 | 0 | 0 | 4 |
| modify_pending_order_payment | 64 | 0 | 0 | 0 |
| modify_pending_order_items | 61 | 0 | 0 | 3 |
| return_delivered_order_items | 60 | 0 | 0 | 4 |
| exchange_delivered_order_items | 60 | 0 | 0 | 4 |
| get_order_details | 32 | 0 | 0 | 32 |
| modify_user_address | 48 | 16 | 0 | 0 |
| find_user_id_by_email | 0 | 0 | 0 | 48 |