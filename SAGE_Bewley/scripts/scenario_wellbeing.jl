# A comparison of steady states on version 2's calibrated quarterly economy: the baseline against a scenario, with the
# wellbeing account (wellbeing_terms.jl, the terms of wellbeing_account.jl) and the standard economic outcomes
# printed for each, so that a reader sees what a shock or a policy does to wellbeing channel by channel. One run
# solves ONE economy (one job per country and scenario) and prints its results at full precision, one per line as
# `RESULT key value`. scenario_diff.py reads the logs of a base run and a scenario run and differences them.
#
#   SAGE_DREAD_CHOICE=1 julia --project=scripts/run_env scripts/scenario_wellbeing.jl CODE SCENARIO [CFG]
#
#   CODE      FR, DE or IT
#   SCENARIO  base      the calibrated economy
#             benefit   the entitled benefit raised by 10 per cent in every quarter of the spell (rrU_vec times 1.1, as
#                       probe_v2_benefit.jl does), the tax held fixed
#             jobloss   the chance of losing one's job (delta, in both cells and every quarter) raised by 25 per cent, the
#                       tax held fixed. An illustrative shock, the same size in every country, not an estimate of any
#                       one recession.
#   CFG       G+S+A by default (GSA). GA is the cheaper check (no belonging, so no families); G and GS also run, with
#             the terms they have. SAGE_DREAD_CHOICE=1 puts dread in choices where the calibration was made so (the
#             probe workflow's dread=1); France's file keeps dread in wellbeing only whatever it is.
#
# Run time: one economy per job. G+S+A took 3.5 to 4.5 hours per country before (S rebuilds the response families
# of the scenario economy, which is most of it), GA far less. A scenario run adds one floor-tax fixed point at the
# baseline's configuration (S off, cheap, the same one the baseline run does anyway).
#
# THE TAX AND THE BUDGET. The scenarios are partial-equilibrium shocks: what households pay is the baseline's.
#   - The unemployment-insurance tax is closed-form (`ui_only_tax_of`, from the labour chain and the public part of the
#     benefit, `rrU_pub_vec`). The benefit scenario leaves `rrU_pub_vec` alone, so the tax is unchanged. The job-loss
#     scenario would raise it (more people in the chain's out-of-work states), so `lumptax` is lowered by that rise and
#     the households' total lump-sum tax stays the baseline's.
#   - The means-tested floor's tax is a fixed point (`floor_tax_of`); both scenarios use the baseline's (`floor_tax_given`).
#     probe_v2_benefit.jl lets it settle again, which here would hide part of the gap. What a job asks (`effort_by_cell`)
#     is also held at the baseline's, as the floor does for itself.
#   - The budget gap printed is what is left to be financed: the floor's (`r.budget_gap`, its outlay less the tax held)
#     plus the insurance's (`budget_gap_ui`: the tax the scenario's own benefit and job-loss rates would need, less the tax
#     held). The insurance part is the closed form on the exogenous chain: at the benefit scenario the public part of the
#     benefit rises by 10 per cent of the household's replacement rate (`rrU_vec`, which is what households receive), and
#     it does NOT follow the households' search response. It is a first-round figure.
#
# WHAT THE SCENARIO LEAVES ALONE. The calibrated patience, search costs (their curvature and levels), the income process
# (refitted on the baseline's job loss and held), the flows into and out of inactivity, the measured ratio of the unemployed's
# participation to the employed's (S) and the social technology. Households' choices (savings, search, hours, taking part)
# and, with S, the response to belonging (the families, rebuilt for this economy as every solve does) adjust.
#
# WELFARE. `welfare_*` are the economy's expected value per head by part (reporting layer, `welfare_ce` in
# sage_modular.jl): the decision utility, with consumption, time, belonging, dread (where it enters choices) and search
# cost as its parts. welfare_ce(base, scenario) gives the consumption-equivalent change between two runs, which
# scenario_diff.py computes from these lines. It is NOT the wellbeing account: the cost of being out of work beyond income
# is in the account only (out_ls = 0), and the account's terms are not summed.
include(joinpath(@__DIR__, "modular_workers.jl"))
include(joinpath(@__DIR__, "wellbeing_terms.jl"))
using Printf
length(ARGS) >= 2 || error("usage: scenario_wellbeing.jl CODE SCENARIO [CFG]  (SCENARIO: base, benefit, jobloss)")
code = uppercase(ARGS[1]); scen = lowercase(ARGS[2]); cfg = length(ARGS) >= 3 ? uppercase(ARGS[3]) : "GSA"
scen in ("base", "benefit", "jobloss") || error("SCENARIO must be base, benefit or jobloss, got $scen")
cfg in ("G", "GA", "GS", "GSA") || error("CFG must be one of G GA GS GSA, got $cfg")
hasS = occursin('S', cfg); hasA = occursin('A', cfg)
say(x...) = (println(x...); flush(stdout))
res(k, v::Real) = say("RESULT ", k, " ", Float64(v) |> repr)
res(k, v) = say("RESULT ", k, " ", v)
BENEFIT_RISE = 0.10          # the entitled benefit
JOBLOSS_RISE = 0.25          # the chance of losing one's job

hasA && get(ENV, "SAGE_DREAD_CHOICE", "0") != "1" && say("NOTE: SAGE_DREAD_CHOICE is not 1: dread is in wellbeing only where the calibration file has it in choices too")
c0 = quarterly_calibrated(code, cfg)
cb = floor_effort(c0)                         # the baseline, with what a job asks pinned (as `_solve` would do) so the scenarios hold it
UI0 = ui_only_tax_of(cb)                      # the insurance tax the households pay
F0 = floor_tax_of(cb)                         # the floor's tax (zero without a floor)
ui_gap = 0.0
if scen == "base"
    c = cb
elseif scen == "benefit"
    isempty(cb.rrU_vec) && error("the benefit profile is empty: the economy has no entitled spell to raise")
    c = SAGEConfig(cb; rrU_vec = (1 + BENEFIT_RISE) .* cb.rrU_vec, floor_tax_given = F0)
    # what the insurance would need to pay the higher benefit: its public part up by the rise in the household's replacement
    isempty(cb.rrU_pub_vec) && error("the public part of the benefit profile is empty: the budget gap cannot be computed")
    cneed = SAGEConfig(c; rrU_pub_vec = cb.rrU_pub_vec .+ BENEFIT_RISE .* cb.rrU_vec)
    global ui_gap = ui_only_tax_of(cneed) - UI0
else
    c1 = SAGEConfig(cb; delta = ntuple(g -> (1 + JOBLOSS_RISE) * cb.delta[g], 2), floor_tax_given = F0)
    need = ui_only_tax_of(c1)
    c = SAGEConfig(c1; lumptax = cb.lumptax + UI0 - need)          # the households pay the baseline's total
    global ui_gap = need - UI0
end
say(@sprintf("%s %s, scenario %s | dread %s, search %s | insurance tax held %.6f, floor tax held %.6f, lump sum %.6f", code, cfg, scen,
             hasA ? string(c.dread_mode) : "off", (hasA && c.search) ? "on" : "off", UI0, F0, c.lumptax))
scen == "benefit" && say(@sprintf("  entitled benefit by quarter %s -> %s", string(round.(cb.rrU_vec, digits = 4)), string(round.(c.rrU_vec, digits = 4))))
scen == "jobloss" && say(@sprintf("  job loss by cell (a quarter) %s -> %s; the insurance would need %.6f against %.6f held", string(round.(cb.delta, digits = 6)),
                                  string(round.(c.delta, digits = 6)), ui_only_tax_of(c), UI0))

# one economy, solved once (no poverty thresholds: the account does not use them), as wellbeing_account.jl does
r = _solve(c, nothing; disk = false, any_thresholds = true)
t = account_terms(code, cfg, c, r, true)

res("code", code); res("cfg", cfg); res("scenario", scen)
res("dread_mode", hasA ? string(c.dread_mode) : "off")
res("search_on", (hasA && c.search) ? 1 : 0)
# the standard outcomes
res("out_of_work_share", r.unemployment)
res("unemployed_share", t.u)
res("inactive_share", t.uN)
res("employed_share", 1 - r.unemployment)
res("unemployment_rate", t.u / (t.u + 1 - r.unemployment))                 # the unemployed (U and L) over the labour force, as the calibration defines it
res("months_out_of_work_36", r.nonemp.months36)                           # after job loss, through every state out of work, capped at 36 months
res("months_out_of_work_48", r.nonemp.months48)
res("hand_to_mouth", r.hand_to_mouth_kvw)
res("hand_to_mouth_4wk", r.hand_to_mouth)
hasS && res("participation_rate", r.rate)
res("consumption", r.consumption)
res("consumption_cell1", r.consumption_cell[1]); res("consumption_cell2", r.consumption_cell[2])
res("consumption_employed", r.consumption_status[1]); res("consumption_out_of_work", r.consumption_status[2])
res("mean_income", r.mean_income); res("mean_labour_income", r.mean_labour_income); res("median_income", r.median_income)
res("mpc", r.mpc); res("mpc12", r.mpc12); res("fall_kolsrud", r.fall_kolsrud)
(hasA && c.search) && (res("search_cost_out", t.xs); res("chance_of_finding_work_U1_cell1", r.search_exit[1][1]); res("chance_of_finding_work_U1_cell2", r.search_exit[2][1]))
# the budget
res("tax_lump_sum_total", r.lumptax)
res("tax_insurance_held", UI0); res("tax_floor_held", F0)
res("floor_outlay", r.floor_outlay)
res("budget_gap_floor", r.budget_gap)
res("budget_gap_ui", ui_gap)
res("budget_gap", r.budget_gap + ui_gap)
# the wellbeing account, per head and year
for (k, term, p, s, n) in t.rows
    res("term_" * k * "_points", p); res("term_" * k * "_share", s)
end
res("account_u", t.u); res("account_gap_unemployed", t.g)
isnan(t.gN) || res("account_gap_inactive", t.gN)
if hasA
    res("dread_ce_all", t.xall); res("dread_ce_in_work", t.xE); res("dread_ce_out_of_work", t.xO)
end
isnan(t.xb) || res("belonging_ce_all", t.xb)
# the decision utility: expected value per head and its parts, overall, by cell and by status (employed, out of work)
w = r.welfare
res("welfare_gamma", SAGEBewley.SAGEParams().γ)
res("welfare_V", w.V); res("welfare_Vc", w.Vc); res("welfare_Ve", w.Ve); res("welfare_Vb", w.Vb); res("welfare_Vd", w.Vd); res("welfare_Vk", w.Vk)
for g in 1:2
    res("welfare_cell$(g)_V", w.cell[g].V); res("welfare_cell$(g)_Vc", w.cell[g].Vc)
    res("welfare_status$(g)_V", w.status[g].V); res("welfare_status$(g)_Vc", w.status[g].Vc)
end
say("DONE")
