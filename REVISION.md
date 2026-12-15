# A9 | Development log, before V2 evaluation
Model: deepseek-flash. All 20 recorded SQL outputs reproduced locally. Both arms solved dev01, 02, 05 and 08 only. Numerical correctness is distinct from blinded success. Bare averaged 531.2 tokens and 0.878 s. V1 averaged 713.0 tokens and 0.945 s. First prompt delta +95 tokens. Each run made one SQL query. The tiny paired development sample supports no general performance claim.

|Task|Bare / V1|Reference|Evidence and V2 response|
|---|---|---|---|
|00|304 / 304|284|Counting raw view rows includes replays. Deduplicate events before aggregation.|
|03|3.75 / 6.25|32.5%|Absolute days 1 and 2 ignore signup date. Match each user to the relative target day.|
|04|140.72 / 140.72|133.74|Refund rows were summed twice for replayed events. Deduplicate by event identity, preserving equal amounts.|
|06|38 / 38|12|Filtering to signups removed all purchase evidence. Use a correlated anti-join on full history.|
|07|22.7273 / 22.7273|23.2558%|44 signup rows represent 43 people. Deduplicate the cohort before computing 10/43.|
|09|489.1 / 4.891|7.175125|Both used net instead of gross and retained replays. Bare also used cents. Gross is 57401 cents over 80 users.|

Even a correct answer can be fragile. dev01 had no replayed purchase on day 14. V1 dev08 counted the union of buyers and refund recipients, equivalent here because every refund follows a purchase in the generator. Inspect these assumptions in blinded review.
The initial V2 draft anticipated duplication and retention risks. After V1, the revision makes the deduplication CTE explicit, adds a correlated exclusion pattern, clarifies gross versus net and requests component counts. No benchmark answers are embedded in the skill. Check repairs and regressions on development data before freezing all conditions. No held-out model outcomes have been used.
