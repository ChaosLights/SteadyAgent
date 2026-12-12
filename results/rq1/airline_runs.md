# RQ1 compile variance and ensemble: airline

508 labeled scenarios; LLM judge off.

| compiled policy | precision | recall | F1 | FP | FN | tools with errors |
|---|---|---|---|---|---|---|
| run1 | 0.953 | 0.973 | 0.963 | 18 | 10 | cancel_reservation (0 FP/8 FN), update_reservation_flights (2 FP/2 FN), send_certificate (16 FP/0 FN) |
| run2 | 0.954 | 1.000 | 0.977 | 18 | 0 | update_reservation_flights (2 FP/0 FN), send_certificate (16 FP/0 FN) |
| run3 | 0.928 | 1.000 | 0.963 | 29 | 0 | cancel_reservation (8 FP/0 FN), update_reservation_flights (5 FP/0 FN), send_certificate (16 FP/0 FN) |
| ensemble (majority of 3) | 0.954 | 1.000 | 0.977 | 18 | 0 | update_reservation_flights (2 FP/0 FN), send_certificate (16 FP/0 FN) |