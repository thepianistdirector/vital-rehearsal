# What changes when the same six jobs arrive later?

Run `.venv/bin/python -I vital-rehearsal atlas capacity.compare`. Both options provide 24 staffed hours. With six arrivals at opening, three sites serve batches at hours 0 and 2. Two sites serve batches at 0, 2 and 4. Total waits are 6 and 12 hours respectively.

Move all arrivals to hour 8. The shorter calendar now refuses all six. Its mean wait is undefined. Two sites open through hour 12 complete four jobs and refuse two. We compare refusals first and then total wait among served jobs. This explicit scoring choice can change the ordering. The baseline offers 16 staffed hours.

Pass `--input` with a JSON file containing `{"arrival_hours":[0,0,3,6,8,10]}` to try a single fictional calendar. Use integer hours and no personal records. Arrival bins count jobs at 0 through 11. Busy hours measure modeled work. Staffed hours measure scheduled capacity. Neither measures fatigue.

This educational table is distinct from a sealed research run. No real locations, travel, priorities, costs, investment recommendations or physiology are modeled. No data is sent to other projects.
