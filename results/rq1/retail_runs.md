# RQ1 compile variance and ensemble: retail

560 labeled scenarios; LLM judge off.

| compiled policy | precision | recall | F1 | FP | FN | tools with errors |
|---|---|---|---|---|---|---|
| run1 | 0.965 | 1.000 | 0.982 | 16 | 0 | modify_user_address (16 FP/0 FN) |
| run2 | 1.000 | 1.000 | 1.000 | 0 | 0 | - |
| run3 | 1.000 | 1.000 | 1.000 | 0 | 0 | - |
| ensemble (majority of 3) | 1.000 | 1.000 | 1.000 | 0 | 0 | - |