# Audit 1 · Reconstructing the baseline

The audit replayed the main A and B tables, recovered missing conditional predictions through selected refits and traced differences to three clipped quantile rows that lost 10% of their mass when a predicted quantile equaled the zero CDF anchor. It restored mass to the first bin and grid cell. Hard assignments stayed the same. In the affected TS2 Cardinal one-year row, probability NLL changed 0.612461 → 0.612453 and B3 KL 0.285118 → 0.285161 bits.

The audit added a spatial complete-reference comparison, isolated from current model fitting with an earlier reserve screened out. Across four TS2 scenes, matched 32-component Student-t and Gaussian BA were 0.8815 and 0.8727. The heavy-tail model's fixed-group mean RMS rose from 0.00491 to 0.00963 in this panel despite improving KL. Audit 3 found that this direction varied with partitions and initialization. A distance-based support check still flagged 54.59% of TS2 WFD features after the recorded DDF overlap exclusion. This measures support under that distance rule.

Restricting DDF00 to a selection closer to other fields reduced estimated field variation. Longer optimization reversed an apparent multi-depth gain in one simulation. These checks informed later controls for selected reference labels and optimization accuracy.
