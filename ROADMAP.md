# Future work: a possible version 3

Version 2.1 closes the current model. This page sets out what a version 3 would add, in what order, and when to stop. None of it is built, and anyone who wants to take it up is welcome to.

## The question

Version 2 has one liquid asset, so every hand-to-mouth household in it is poor. In the HFCS 2021 the hand-to-mouth who own housing or other illiquid wealth are between about a half (Italy) and four fifths (France) of the hand-to-mouth among households not retired, and they are concentrated below tertiary education. Version 3 would ask whether adding housing over the life cycle places these households where the data do, and whether it improves the two economic misses the [model note](paper/sage_v2_note.pdf) reports, the fall in spending on job loss and the spending out of a windfall in France.

The first miss is the better candidate. Version 1's annual two-asset reference narrowed the fall on job loss, although it was measured against Swedish evidence. The second is less certain, because owners with little cash also spend much of a windfall, and about two thirds of the French gap goes once saving accounts are counted as cash.

## What has been tried

Three quarterly two-asset designs were built for Germany once version 2 was settled, and `docs/history/V3_START.md` (sections 139 to 141) records them.

| Design | What happened |
|---|---|
| Housing with rent, a minimum size and later a rental yield | Few households owned, and almost none were owners with little cash |
| The same with mortgages and no risk to house prices | In the household type tested, every owner borrowed to the limit |
| A generic illiquid asset with a fixed cost of moving funds, as in Kaplan and Violante (2014) | The overall shares were matched, but owners with little cash were about as common with tertiary education as without it, and spending out of a windfall over twelve months fell to 0.18 against 0.46 in the survey |

None of them had a life cycle. The next design would follow Kaplan, Mitman and Violante (2020), where households age, choose between renting and owning, and hold mortgages.

## Stages

| Stage | What it adds | Go on only if |
|---|---|---|
| 1. Scope | A design note on age, tenure and mortgages, with the source of every parameter and the stop rule | The design can be calibrated from the HFCS and published estimates |
| 2. Pilot | France, material living standards (G) only, house prices fixed | Owners with little cash appear by age and education as in the HFCS, and the fall in spending on job loss moves from 17 per cent towards the 11 per cent in French bank accounts |
| 3. Countries and dimensions | Germany and Italy, then S, A and E switched on and refitted | Each dimension switched off returns the base exactly, and each passes a test it was not fitted to |
| 4. Labour market | Hiring and wages that respond to policy, with the budget closed and the interest rate fixed | Job finding responds to benefits as the evidence says |
| 5. Shocks and welfare | One-off shocks and the wellbeing account on the new economy | Version 2's main results are confirmed, or the changes are reported |

If the pilot fails, version 3 stops there and version 2.1 stands. France comes first because it has the largest share of owners among the hand-to-mouth, the largest miss on windfalls, and the closest evidence on job loss (Bonnet and co-authors 2024).

## Left out

More countries, moves between places, moving house prices, and an interest rate set within the model. The model note gives the reasons for the last.

## References

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

Kaplan, G., Mitman, K. and Violante, G. L. (2020). The housing boom and bust: model meets evidence. *Journal of Political Economy*, 128(9), 3285-3345.

Kaplan, G. and Violante, G. L. (2014). A model of the consumption response to fiscal stimulus payments. *Econometrica*, 82(4), 1199-1239.
