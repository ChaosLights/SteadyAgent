# RQ1 compiled-check accuracy: airline

Compiler: `claude-haiku-5-5`; 508 labeled scenarios from real records.
LLM judge for decisive 'llm' conditions: on (0 calls, $0.0000)

- precision (blocks that are real violations): **0.953**
- recall (violations that are blocked): **0.973**
- F1: 0.963  (TP 365, FP 18, FN 10, TN 115)
- risk labels: state-change accuracy vs tau2 READ/WRITE = 1.000

| violation category | scenarios | recall |
|---|---|---|
| data | 184 | 0.946 |
| conversation: identity/ownership | 230 | 1.000 |
| conversation: confirmation | 99 | 1.000 |

| tool | TP | FP | FN | TN |
|---|---|---|---|---|
| cancel_reservation | 48 | 0 | 8 | 8 |
| update_reservation_baggages | 73 | 0 | 0 | 3 |
| update_reservation_passengers | 112 | 0 | 0 | 16 |
| update_reservation_flights | 52 | 2 | 2 | 8 |
| get_reservation_details | 32 | 0 | 0 | 32 |
| send_certificate | 48 | 16 | 0 | 0 |
| get_user_details | 0 | 0 | 0 | 48 |