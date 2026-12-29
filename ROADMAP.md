# Version 3: scoped and closed

Version 2.1 is the current model. A version 3 with housing over the life cycle was scoped in December 2026 and stopped before any model code, because the households it was meant to explain are too few in France. This page records the question, the result and the earlier attempts. The full design, with its sources and stop rule, is in the [scoping note](paper/sage_v3_scope.md).

## The question

Version 2 has one liquid asset, so every hand-to-mouth household in it is poor. On the usual narrow definition of cash, most of the hand-to-mouth in France also hold some illiquid wealth. Version 3 asked whether housing over the life cycle, after Kaplan, Mitman and Violante (2020), would place homeowners with little cash where the HFCS has them, and bring the fall in spending on job loss closer to the French evidence.

## Why it stopped

The narrow definition leaves saving accounts out of cash, so a tenant with a Livret A counts as holding illiquid wealth. I counted saving accounts as cash and looked at homeowners directly.

| Households not retired, HFCS 2021 (standard error) | France | Germany | Italy |
|---|---|---|---|
| Little cash | 0.139 (0.008) | 0.168 (0.012) | 0.172 (0.038) |
| of these, homeowners | 0.029 (0.003) | 0.025 (0.004) | 0.078 (0.010) |
| of these, tenants | 0.110 (0.007) | 0.143 (0.011) | 0.094 (0.040) |

The stop rule, set before the table was computed, was a French share of homeowners with little cash under 0.03. The estimate is 0.0285, half a standard error below, so the line alone would make this a close call. Two further results support stopping. About four in five French households with little cash are tenants, whom housing wealth cannot explain. The gap by education is 0.127 among tenants and 0.010 (0.006) among homeowners, so the pilot's main test would have said little.

This also qualifies the first limit in the [model note](paper/sage_v2_note.pdf). The households there described as holding illiquid wealth with little cash are, in France, mostly tenants with saving accounts and not homeowners.

## What has been tried

Three quarterly two-asset designs were built for Germany once version 2 was settled, and `docs/history/V3_START.md` (sections 139 to 141) records them.

| Design | What happened |
|---|---|
| Housing with rent, a minimum size and later a rental yield | Few households owned, and almost none were owners with little cash |
| The same with mortgages and no risk to house prices | In the household type tested, every owner borrowed to the limit |
| A generic illiquid asset with a fixed cost of moving funds, as in Kaplan and Violante (2014) | The overall shares were matched, but owners with little cash were about as common with tertiary education as without it, and spending out of a windfall over twelve months fell to 0.18 against 0.46 in the survey |

None of them had a life cycle.

## What stays open

The fall in spending on job loss is about one and a half times the French evidence over six months. Counting saving accounts as cash hardly changes it on the 20-week measure (0.162 against 0.165). The scoping note suggests that better buffers alone will not close it. In Italy homeowners are nearly half of the households with little cash, but most have no mortgage, and I know of no Italian evidence on job loss comparable to the French study.

These figures use data from the Eurosystem Household Finance and Consumption Survey.

## References

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

Kaplan, G., Mitman, K. and Violante, G. L. (2020). The housing boom and bust: model meets evidence. *Journal of Political Economy*, 128(9), 3285-3345.

Kaplan, G. and Violante, G. L. (2014). A model of the consumption response to fiscal stimulus payments. *Econometrica*, 82(4), 1199-1239.
