---
title: "SAGE: wellbeing inside a calibrated household economy"
subtitle: "A brief for researchers in wellbeing and beyond-GDP measurement"
author: "Alessandro Conway"
date: "December 2026"
geometry: margin=2.5cm
fontsize: 11pt
linestretch: 1.15
---

# Why this model

Economic policy and economic life shape wellbeing well beyond income. The beyond-GDP literature documents this at length, and the SAGE framework of Lima de Miranda and Snower (2020) organises it in four dimensions: solidarity, agency, gain and environment. Yet the models used to inform economic policy still count welfare as consumption and leisure, and price everything else at zero. A recession in such a model costs what it takes from spending, and a reform is judged on what it adds to it.

I set out to build something in between: a model mainstream enough to be tested, used and accepted by economists, whose households nonetheless care about and respond to more than consumption and leisure. It began as my master's thesis at Sciences Po (Conway 2020), and I rebuilt it in 2026 on the Eurosystem Household Finance and Consumption Survey (HFCS), with current numerical methods and open code.

# What it is

SAGE is a heterogeneous-household economy with one liquid asset and a quarterly period, calibrated separately to France, Germany and Italy. Households save, lose and find work, and draw unemployment benefits as each country's rules pay them, month by month until entitlement runs out (OECD TaxBEN). Unemployment lasts as long as the Labour Force Survey says it does, and households choose how hard to look for work. Each country has its own income inequality, its own share of households living hand to mouth, its own labour market and its own benefit system. Every parameter is a published estimate, fitted to a named moment, or a stated normalisation.

Beside material living standards (gain, G), three dimensions can be switched on: social participation (S), agency (A) and environment (E). They are written as modules, so that the model with all four on is one economy, and switching any of them off returns the standard model exactly, which I test for every pair.

# Two ledgers: what people choose and what they experience

In a standard model the same thing drives choices and measures welfare. Households in SAGE still maximise their utility, which is what makes the model testable, but they care about more, and the model keeps a second ledger of what people experience, measured in points of life satisfaction on the 0 to 10 scale. Some economic forces reach both ledgers and some only the second. Each dimension is a channel through which the economy reaches wellbeing.

| | Economic force | Does it change what people do? | What it costs or adds in wellbeing |
|---|---|---|---|
| G | Losing one's job, and for how long | Through income only | The life-satisfaction gap of the unemployed and inactive beyond lost income (European Social Survey) |
| A | The risk of losing one's job next year | Yes: households save more and search harder | Dread, felt in work and more sharply out of work (Kőszegi and Rabin's anticipation, at Pagel's calibrated weight, carried over as a convention) |
| S | Time, income and whether others take part | Yes: taking part is a choice that rises with others' participation | The value of taking part (Meier and Stutzer 2008) |
| E | Where one lives: access to work, commuting, air | Yes through work and commuting, no through air | Air quality (PM2.5 against the WHO guideline) and commuting (Stutzer and Frey 2008) |

The agency channel shows most clearly that wellbeing changes behaviour. In Germany, the fear of losing one's job is what keeps households holding precautionary buffers. Take dread out of their choices, with every other parameter held, and the share living hand to mouth rises from 0.26 to 0.44, and the share of households out of work, unemployed and inactive together, from 9.9 to 10.9 per cent, which in my view reflects weaker search once the coming year no longer weighs on their choices. In other words, an emotional cost of the economy reshapes saving and job search, which a model of consumption and leisure alone cannot show.

# What a shock means for wellbeing

I ran two scenarios against the calibrated economy of each country: a 25 per cent rise in the risk of losing one's job, and a 10 per cent rise in unemployment benefits. Both use the model with gain and agency on (G+A), and each compares two steady states at a fixed interest rate and fixed wages. Social participation barely enters these questions. In Germany, where I also ran the full G+S+A model, every result below moves by at most six per cent with S on, none of the rounded figures changes, and the value of taking part changes by less than a ten-thousandth of a point.

| | France | Germany | Italy |
|---|---|---|---|
| **Risk of job loss up 25 per cent** | | | |
| Unemployment rate, percentage points | +1.6 | +0.6 | +1.6 |
| Consumption per head | −1.2% | −0.3% | −1.1% |
| Lost consumption, in WELLBYs | −0.023 | −0.006 | −0.022 |
| Dread, in work | −0.004 | −0.001 | −0.002 |
| Dread, out of work | −0.005 | −0.001 | −0.005 |
| Out of work, beyond income | −0.016 | −0.006 | −0.017 |
| Cost of financing the extra benefits, in WELLBYs | −0.015 | −0.004 | −0.010 |
| Standard welfare (consumption equivalent), before financing | −1.7% | −0.6% | −2.2% |
| Standard welfare without dread, before financing | −1.7% | −0.4% | −1.5% |
| **Unemployment benefits up 10 per cent** | | | |
| Unemployment rate, percentage points | +0.2 | +0.1 | +0.2 |
| Consumption of those out of work | +3.8% | +1.8% | +3.3% |
| Consumption, in WELLBYs, before financing | +0.004 | +0.001 | +0.004 |
| Dread, in work | +0.008 | +0.007 | +0.004 |
| Dread, out of work | +0.002 | +0.000 | +0.001 |
| Out of work, beyond income | −0.002 | −0.001 | −0.002 |
| Cost of financing, in WELLBYs | −0.008 | −0.003 | −0.006 |
| Standard welfare, before financing | +0.35% | +0.41% | +0.59% |
| Standard welfare without dread, before financing | +0.35% | +0.04% | +0.23% |

*Points of life satisfaction per head and year unless stated. Consumption converts to WELLBYs through the Green Book's coefficient on log income (HM Treasury 2021), applied to average consumption. In both scenarios the financing cost is the extra outlay on benefits at the baseline tax, taken from everyone's consumption, and is a first-round figure. France holds dread in wellbeing only, so its standard welfare excludes it, while Germany's and Italy's includes the dread part of lifetime value. The row without dread is therefore the one to compare across countries. The two dread rows are each status's dread times its share of households and sum to the total within 0.002.*

When job loss becomes more likely, the costs beyond income are of the same order as the material loss. In France, dread and the gap of those out of work together cost 0.025 points per head, against 0.023 for lost consumption and a further 0.015 for paying the extra benefits. In France and Italy, however, most of the rise in dread falls on people out of work, 60 and 71 per cent of it, against 41 per cent in Germany, and their dread may already be part of their measured gap. Counting only the dread of people in work, the terms beyond income make up 34 to 43 per cent of the total cost across the three countries, and counting all of it, 40 to 47 per cent. With dread left out entirely, the share is still 30 to 38 per cent, the measured gap of those out of work alone. In other words, a model of consumption alone would miss between a third and a half of the wellbeing cost of greater insecurity.

More generous benefits show the same channel from the other side. At the model's own fall in consumption on job loss, their largest gain in wellbeing comes from lower dread, mostly among people in work. In and out of work together it exceeds the cost of financing in France and Germany and nearly matches it in Italy. The gap of those out of work widens slightly, since spells lengthen by about a third of a month. In Germany, where dread does most to shape choices, households also hold smaller buffers once benefits rise, and the hand-to-mouth share goes up by four percentage points. Dread, however, anticipates that fall, which is about one and a half times the one measured in French bank accounts (Bonnet and co-authors 2024). With the gap shrunk to match the French evidence, which Germany and Italy borrow for want of studies of their own, and choices held, the gain from lower dread is 0.005, 0.002 and 0.002 points per head in France, Germany and Italy, below the cost of financing in all three. The model also overstates what benefits are worth as insurance more generally (see the limits). I read these numbers as the size and direction of each channel, and not as the case for a reform.

The household model adds three things to a calculation that multiplies the measured gap of the jobless by the rise in unemployment. It produces the rise in unemployment itself, through the search households choose as their buffers and benefits change. It spreads the loss of consumption across households according to their buffers, so that those close to hand to mouth lose most. It also prices the extra benefits against everyone's consumption. The gap itself comes from survey data and is not modelled.

## Place, commuting and community

I ran the same two scenarios separately for cities, towns and suburbs, and rural areas, with E on. Summed with population weights, the three places reproduce the national results to within a tenth of a percentage point of the share out of work and a thousandth of a point of dread. In France and Italy a higher risk of job loss costs about the same per head in every type of place, within a fifth, with rural Italy hit hardest. In Germany dread rises about equally everywhere, but the cities lose about twice as much per head as rural areas in consumption and in the gap of those out of work, because the model's German cities start from an unemployment rate of 3.8 per cent against 1.7 in rural areas, so the same rise in risk reaches more people.

Commuting may be as large an environmental cost as air quality. At the fixed-effects estimate of Stutzer and Frey (2008) and Eurostat's commuting times by type of place, it costs 0.10, 0.11 and 0.09 points per head in France, Germany and Italy, more than air quality in France and Germany and slightly less in Italy. I treat it as an upper bound, since Dickerson, Hole and Munford (2014) find no evidence that longer commutes lower life satisfaction. The estimate also leaves income out, so it is the cost that remains after any higher pay for a longer commute. When job loss becomes more likely, fewer people commute and the term improves by 0.001 to 0.003 points, but the measured gap of the jobless already nets out the commute they no longer make, so I report that change and do not add it.

Higher unemployment may also weigh on people in work through a channel the model leaves out. Clark, Knabe and Rätzel (2010) estimate how much a higher local unemployment rate lowers the life satisfaction of people in work. Applied to the rise in unemployment, their estimate gives 0.006, 0.002 and 0.007 points per head, above the model's dread in work at full size. It does not test that dread, however, since they find that men with secure prospects are hurt most and insecure men less, the opposite of what fear for one's own job would give. I therefore report it as an alternative to dread in work and do not add the two. With this estimate in place of dread in work, the terms beyond income make up 37 to 46 per cent of the cost of greater insecurity, within the range above. The estimate cannot value more generous benefits, since it sees only the unemployment rate.

Social participation needed its own scenario. Weakening the community fabric by 10 per cent lowers participation by 1.2, 1.4 and 0.8 percentage points and costs 0.0008, 0.0010 and 0.0005 points per head, while consumption, unemployment and buffers do not move at the sixth decimal. In the model, taking part draws on time and on others' participation, and the participation of people out of work is set at its measured ratio to that of people in work, so S neither amplifies labour-market shocks nor absorbs them. This is why it barely entered the scenarios above. In choices, the same loss is worth 0.07, 0.35 and 0.08 per cent of consumption, about two to seven times its value in the account, which is the gap on taking part noted in the limits.

# How to read the switches

The switches answer two different questions. Comparing configurations, each recalibrated to the same data, shows what a dimension explains: the hand-to-mouth share barely moves, by construction, since every configuration is fitted to it. Removing a dimension at fixed parameters, as in the German example above, shows what it does: it is a decomposition of mechanisms, in the way Kaplan, Moll and Violante (2018) split the effect of monetary policy into direct and indirect channels. The full model is a country's picture, and the switches show how much of a result comes from each channel. I do not claim that wellbeing has exactly these four dimensions. The model takes the SAGE framework as a lens and asks what the data imply about each dimension, and what a policy does through it.

# Adding it up

The account reports each term on its own, in points per head and per year, so that one point for one person over a year is one WELLBY. It can be added up in two ways. Summed in WELLBYs, each term counts by how much it moves life satisfaction, with the caveat that among the jobless dread may overlap with their measured gap. Weighted by what people say matters to them, using the per-country weights of the OECD Better Life Index's users (February 2024, about 17,000 users each in France and Germany and 6,000 in Italy), the sum moves by at most a tenth, since users weight the eleven topics nearly equally.

The comparison carries a finding of its own. Better Life Index users rank community tenth of eleven topics in all three countries, and civic engagement last. Yet in the World Happiness Report's analysis across countries (Helliwell and co-authors 2025), the share of people with someone to count on is among the strongest predictors of national life satisfaction. What people say matters and what moves their wellbeing disagree most on social life, which is the gap between the two ledgers again, this time in survey data.

# Why one asset is enough for these questions

Economies with one asset and uninsured households are the standard tool for questions of precaution, unemployment insurance and inequality in buffers. Aiyagari (1994) and Huggett (1993) set out the class, Hansen and İmrohoroğlu (1992) used it to design unemployment insurance with moral hazard, Krusell, Mukoyama and Şahin (2010) placed it in a labour market with matching, and McKay, Nakamura and Steinsson (2016) built a widely used model of monetary policy on it. Calibrated to liquid wealth, as SAGE is, such models produce spending responses of about the right size (Kaplan and Violante 2022). A second, illiquid asset matters mainly for households with housing or pension wealth and little cash, and for the size of spending in the first year. It would sharpen the model and is a natural extension, but the questions here, insecurity, buffers against job loss and participation, sit within the one-asset model's home ground.

# Limits

The model is in partial equilibrium: the interest rate is the measured real return on deposits, held fixed as the three countries share a monetary policy, and wages are fixed. Scenarios are comparisons of steady states, not paths over time. Spending out of a windfall within twelve months is above the survey in France and Germany, and the fall in spending over six months out of work is about one and a half times the French evidence (0.17 against 0.11), and on a shorter Swedish measure four to five times the estimate of Kolsrud and co-authors (2018), so the model overstates what benefits are worth as insurance, while it understates how much of the search response comes from cash on hand. Its welfare effects of benefit reforms are therefore illustrations of mechanisms. Dread, the model's most original term, is best read at two values, neither of which is a bound. It halves if households look one quarter ahead and not a year, and it is not separately identified from patience, so the German decomposition above holds at fixed patience only. Its weight is a convention carried over from an annual life-cycle model, exact only for a household with no assets. It also anticipates the fall in consumption on job loss, which the model overstates. With the gap between resources in work and out of work shrunk so that the fall matches the French evidence, and choices held, a rescaled value of dread is 0.025, 0.017 and 0.013 points per head in France, Germany and Italy, against 0.046, 0.054 and 0.037 at the model's own fall. Lost consumption is converted to WELLBYs at the coefficient for average consumption, which understates a loss concentrated on the jobless. The financing cost is a first-round lump-sum figure and is not re-solved. The model's own value of taking part lies above the evidence, by about seven times in Germany. France cannot carry dread in its choices and holds it in wellbeing only. The model note states each limit with its evidence.

# Using it

The code, the model note and every table are public at github.com/conway1521/sage_macro, under the MIT licence, and a fork can run any configuration on GitHub's free runners. For researchers in wellbeing, the model offers three things: what-if questions answered in WELLBYs channel by channel, the distribution of costs across education, place and buffers, and a measured cost of insecurity among people in work. It is not a forecasting tool, and extending it to a new country requires HFCS targets and some days of computing.

*This brief uses data from the Eurosystem Household Finance and Consumption Survey. Results are aggregates, and cells with fewer than 30 unweighted households are suppressed.*

# References

Aiyagari, S. R. (1994). Uninsured idiosyncratic risk and aggregate saving. *Quarterly Journal of Economics* 109(3), 659-684.

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

Clark, A. E., Knabe, A. and Rätzel, S. (2010). Boon or bane? Others' unemployment, well-being and job insecurity. *Labour Economics* 17(1), 52-61.

Conway, A. (2020). Wellbeing and macroeconomics: a SAGE approach. Master's thesis, Sciences Po.

Dickerson, A., Hole, A. R. and Munford, L. A. (2014). The relationship between well-being and commuting revisited: does the choice of methodology matter? *Regional Science and Urban Economics* 49, 321-329.

Hansen, G. D. and İmrohoroğlu, A. (1992). The role of unemployment insurance in an economy with liquidity constraints and moral hazard. *Journal of Political Economy* 100(1), 118-142.

Helliwell, J. F., Layard, R., Sachs, J. D., De Neve, J.-E., Aknin, L. B. and Wang, S. (eds.) (2025). *World Happiness Report 2025*. Wellbeing Research Centre, University of Oxford.

HM Treasury (2021). *Wellbeing guidance for appraisal: supplementary Green Book guidance*. London: HM Treasury.

Huggett, M. (1993). The risk-free rate in heterogeneous-agent incomplete-insurance economies. *Journal of Economic Dynamics and Control* 17(5-6), 953-969.

Kaplan, G., Moll, B. and Violante, G. L. (2018). Monetary policy according to HANK. *American Economic Review* 108(3), 697-743.

Kaplan, G. and Violante, G. L. (2022). The marginal propensity to consume in heterogeneous agent models. *Annual Review of Economics* 14, 747-775.

Kolsrud, J., Landais, C., Nilsson, P. and Spinnewijn, J. (2018). The optimal timing of unemployment benefits: theory and evidence from Sweden. *American Economic Review* 108(4-5), 985-1033.

Kőszegi, B. and Rabin, M. (2009). Reference-dependent consumption plans. *American Economic Review* 99(3), 909-936.

Krusell, P., Mukoyama, T. and Şahin, A. (2010). Labour-market matching with precautionary savings and aggregate fluctuations. *Review of Economic Studies* 77(4), 1477-1507.

Lima de Miranda, K. and Snower, D. J. (2020). Recoupling economic and social prosperity. *Global Perspectives* 1(1), 11867.

McKay, A., Nakamura, E. and Steinsson, J. (2016). The power of forward guidance revisited. *American Economic Review* 106(10), 3133-3158.

Meier, S. and Stutzer, A. (2008). Is volunteering rewarding in itself? *Economica* 75(297), 39-59.

Pagel, M. (2017). Expectations-based reference-dependent life-cycle consumption. *Review of Economic Studies* 84(2), 885-934.

Stutzer, A. and Frey, B. S. (2008). Stress that doesn't pay: the commuting paradox. *Scandinavian Journal of Economics* 110(2), 339-366.
