# Version 3: firms that respond

Version 2.1 is the current model and does not wait for this page. Version 3 is a proposal and nothing here is built. It would let hiring, and with it the chance of finding work, respond to policy, where version 2.1 holds both fixed.

## The question

When benefits or job security change, firms change how much they hire. Does that overturn what version 2.1 says about wellbeing?

## Why this one

**Version 2.1 cannot answer it, and the evidence disagrees on the sign.** When benefits rise, people search less. What firms do next decides the final effect.

| Evidence | What firms' response does | Effect on unemployment, against the household response alone |
|---|---|---|
| Austria, longer benefits for older workers (Lalive, Landais and Zweimüller 2015) | Other job seekers find work faster, since fewer compete for the same jobs | about a quarter smaller |
| Germany, the Hartz IV cut (Hochmuth and co-authors 2021) | Firms post more vacancies when benefits fall | about twice as large |

Landais, Michaillat and Saez (2018) show why both can happen. If jobs are scarce, less search by some leaves more jobs for others. If higher benefits push up wages, firms hire less.

**It could change my published results.** In version 2.1 a 10 per cent rise in benefits gains 0.004, 0.004 and 0.001 points of life satisfaction a head in France, Germany and Italy with dread at full size. Those totals leave out the cost of longer spells to the budget, and any response by firms. A rough calculation of mine, scaling the published terms, gives this (`data/labour/firm_response_rough.py`).

| Total effect, points a head | France | Germany | Italy |
|---|---|---|---|
| As published | 0.004 | 0.004 | 0.001 |
| Longer spells charged to the budget, firms do not respond | 0.002 | 0.003 | 0.000 |
| and firms respond as in Austria | 0.003 | 0.004 | 0.001 |
| and firms respond as in Germany | -0.003 | 0.001 | -0.003 |

The sign turns in France and Italy. With dread at its smaller size the total is negative in every row, so firms then change how large the loss is and not its direction.

**It is a real gap in the literature.** The closest model is Ábrahám, Brogueira de Sousa, Marimon and Mayr (2023), with incomplete markets, search effort and inactivity in 16 euro area countries. Job offers there arrive at fixed rates, and welfare is consumption and effort. I know of no model that joins hiring that responds to policy with dread, belonging and the cost of being out of work beyond income. A proper search comes before I claim that in print.

**It respects what is settled.** The interest rate stays fixed. Nothing is recalibrated, because the firm side is set so that today's policy returns version 2.1 exactly. It was also the step after version 2 in my October roadmap.

## What it will not do

It does not fix the fall in spending after a job loss, which stays at 16.7 per cent against 11.3 in France. Three attempts did not close that gap: [housing](paper/sage_v3_scope.md), [better labour data](paper/sage_v2_job_loss_check.md) and [beliefs](paper/sage_v2_beliefs_check.md). Results that rest on it, dread above all, are reported at both sizes as they are now.

## The design

| Part | Version 2.1 | Version 3 | Source |
|---|---|---|---|
| Chance of finding work | depends on search effort | effort times how many jobs there are for each job seeker | Krusell, Mukoyama and Şahin (2010) |
| Hiring | none | firms hire until the last worker covers the wage and the cost of recruiting | Landais, Michaillat and Saez (2018) |
| Wages | fixed | fixed in the main case, with a response to benefits as the alternative | Jäger, Schoefer, Young and Zweimüller (2020) |
| Budget | a first-round cost shown beside the result | the tax closes it, longer spells included | version 2.1's tax |
| Households, dimensions, interest rate | version 2.1 | unchanged | |

**The main case is scarce jobs with fixed wages.** Three findings support it. Wages in Austria moved by less than one cent for each extra dollar of benefits, and a response above three cents is rejected. French reservation wages did not move with longer benefits (Le Barbanchon, Rathelot and Roulet 2019). In a French experiment, help for some job seekers came partly at the expense of others, above all where jobs were scarce (Crépon and co-authors 2013). The German result goes the other way, so it is carried through every table as the second case and not hidden in an appendix.

| Parameter | Value or moment | Status |
|---|---|---|
| Response of matches to unemployment | France 0.52, Germany 0.68 (Burda and Wyplosz 1994, in Petrongolo and Pissarides 2001) | In hand, but the data end in 1993 |
| The same, Italy | the survey's range, 0.5 to 0.7 | a transfer, flagged |
| Vacancy rate, 2019 | 2.2, 3.3 and 1.4 per cent (Eurostat `jvs_a_rate_r2`) | in hand, coverage of small firms to check |
| Cost of recruiting | a published share of labour costs, 2.5 per cent in the United States | European figure to find |
| How fast the value of an extra worker falls | fitted to the Austrian result | a transfer to all three countries, flagged |
| Response of wages to benefits, second case | fitted to the German result | a transfer to France and Italy, flagged |

## Stages and stop rules

The lines are set now, before any run.

| Stage | Work | Go on only if |
|---|---|---|
| **0. Does it matter?** | The table above done properly on the model's own flows, with the parameters read at source. No household is solved again. | In at least one country, the benefit result changes sign or moves by more than half between the two cases, and every parameter has a source or a moment |
| **1. The firm side** | France with G alone, on GitHub | Today's policy returns version 2.1 to six decimals, there is one equilibrium, and both published responses can be reproduced within a tenth |
| **2. France, G and A** | Benefits up 10 per cent and job loss up 25 per cent, with the budget closed | The tests below hold |
| **3. Germany, Italy, then S and E** | The same scenarios | Each dimension switched off returns the model without it exactly |
| **4. Release** | Results, note and notebook page | Version 2.1's results are confirmed, or the changes are reported |

**Tests, none of them used in the fit**

| Test | Pass |
|---|---|
| The French experiment: help for a share of job seekers lowers job finding among the others | right sign in the main case, and a larger effect when jobs are scarcer |
| Germany's benefit cut of 2005 | unemployment falls by between 0.7 points, the direct effect alone (Price 2026), and 2.2, the full effect (Hochmuth and co-authors) |
| Vacancies and unemployment | move in opposite directions when hiring falls, by a size compared with the data |

If stage 0 fails, version 3 stops with nothing built. If the French experiment has the wrong sign, the main case is wrong for France and the pilot stops. No line moves after a run has been seen.

**Computing.** The household side is solved at a few values of the chance of finding work, in parallel on GitHub, and the equilibrium is read between them and then checked with one full solve. With G alone a solve takes about an hour. With all of G, S and A it takes three and a half to four and a half, which is why S comes last.

## What could go wrong

1. The two main responses come from Austria and Germany, and neither is French or Italian. The results may end as a range and not a number.
2. The Austrian reform covered older workers in some regions for a few years. A lasting national reform could work differently, and the authors expect the effect to be larger in the short run.
3. The matching estimates are old.
4. The total effect of benefits is small in every case, so the finding may be that its sign cannot be settled. That would still correct what version 2.1 suggests.

## Candidates I set aside

| Candidate | In the literature | Why not first |
|---|---|---|
| Lasting pay losses after a job loss | Bertheau and co-authors (2023), seven countries, France and Italy among them | It would make the fall in spending larger, and Germany is not covered. The best second step, since it bears on what job loss costs in wellbeing. |
| A second earner who can work more | Blundell, Pistaferri and Saporta-Eksten (2016) | Benefits already count the partner's income. A choice of hours for two people is a new model. |
| Wealth at the top | Returns that differ between people (Fagereng, Guiso, Malacrino and Pistaferri 2020) | A real miss, with little bearing on job loss or the dimensions. |
| Paths over time | Auclert, Bardóczy, Rognlie and Straub (2021) | Follows naturally once firms respond. |
| An interest rate set within the model | | I keep it fixed, for the reasons in the [model note](paper/sage_v2_note.pdf). |

## References

I have read the relevant parts of the papers marked with a star. For the others I have seen only the abstract or a summary so far, and each is to be read at source in stage 0.

* Ábrahám, Á., Brogueira de Sousa, J., Marimon, R. and Mayr, L. (2023). On the design of a European Unemployment Insurance System. *European Economic Review*, 156, 104469. (star)
* Auclert, A., Bardóczy, B., Rognlie, M. and Straub, L. (2021). Using the sequence-space Jacobian to solve and estimate heterogeneous-agent models. *Econometrica*, 89(5), 2375-2408.
* Bertheau, A. and co-authors (2023). The unequal consequences of job loss across countries. *American Economic Review: Insights*, 5(3), 393-408.
* Blundell, R., Pistaferri, L. and Saporta-Eksten, I. (2016). Consumption inequality and family labor supply. *American Economic Review*, 106(2), 387-435.
* Crépon, B., Duflo, E., Gurgand, M., Rathelot, R. and Zamora, P. (2013). Do labor market policies have displacement effects? Evidence from a clustered randomized experiment. *Quarterly Journal of Economics*, 128(2), 531-580.
* Fagereng, A., Guiso, L., Malacrino, D. and Pistaferri, L. (2020). Heterogeneity and persistence in returns to wealth. *Econometrica*, 88(1), 115-170.
* Hochmuth, B., Kohlbrecher, B., Merkl, C. and Gartner, H. (2021). Hartz IV and the decline of German unemployment: a macroeconomic evaluation. *Journal of Economic Dynamics and Control*. (star, in the 2019 working version, IZA DP 12260. A later version puts firms' share at about 41 per cent, which I have still to read.)
* Jäger, S., Schoefer, B., Young, S. and Zweimüller, J. (2020). Wages and the value of nonemployment. *Quarterly Journal of Economics*, 135(4), 1905-1963.
* Krusell, P., Mukoyama, T. and Şahin, A. (2010). Labour-market matching with precautionary savings and aggregate fluctuations. *Review of Economic Studies*, 77(4), 1477-1507.
* Lalive, R., Landais, C. and Zweimüller, J. (2015). Market externalities of large unemployment insurance extension programs. *American Economic Review*, 105(12), 3564-3596. (star, in the 2013 working version, IZA DP 7650, where the figure is 0.265. The published figure is to check.)
* Landais, C., Michaillat, P. and Saez, E. (2018). A macroeconomic approach to optimal unemployment insurance: theory. *American Economic Journal: Economic Policy*, 10(2), 152-181. (star)
* Le Barbanchon, T., Rathelot, R. and Roulet, A. (2019). Unemployment insurance and reservation wages: evidence from administrative data. *Journal of Public Economics*, 171.
* Petrongolo, B. and Pissarides, C. A. (2001). Looking into the black box: a survey of the matching function. *Journal of Economic Literature*, 39(2), 390-431. (star)
* Price, B. M. (2026). The duration and wage effects of long-term unemployment benefits: evidence from Germany's Hartz IV reform. *Review of Economic Studies*. (star, abstract and introduction)
