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
#             community the community fabric (omega, a scalar in `SAGEConfig`) cut by 10 per cent, so that taking part
#                       is worth less to everyone before anyone chooses (the argument of belonging is
#                       omega + (1 - omega) * participation). The size is a stated normalisation, not an estimate. The
#                       budget is unchanged (nothing in it depends on omega), so the insurance gap is zero. Needs S: with
#                       no belonging, omega does nothing, and the run stops.
#   CFG       G+S+A by default (GSA). GA is the cheaper check (no belonging, so no families); G and GS also run, with
#             the terms they have. SAGE_DREAD_CHOICE=1 puts dread in choices where the calibration was made so (the
#             probe workflow's dread=1); France's file keeps dread in wellbeing only whatever it is.
#
# Run time: one economy per job. G+S+A took 3.5 to 4.5 hours per country before (S rebuilds the response families
# of the scenario economy, which is most of it), GA far less. The community scenario is the same size of job: omega is not
# in a family's cache key (sage_modular.jl, `family_cache_key`), so its families equal the baseline's, but this script solves
# with `disk = false`, so they are rebuilt all the same. A scenario run adds one floor-tax fixed point at the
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
include(joinpath(@__DIR__, "scenario_print.jl"))     # say, res and the RESULT lines (shared with scenario_places.jl)
using Printf
length(ARGS) >= 2 || error("usage: scenario_wellbeing.jl CODE SCENARIO [CFG]  (SCENARIO: base, benefit, jobloss, community)")
code = uppercase(ARGS[1]); scen = lowercase(ARGS[2]); cfg = length(ARGS) >= 3 ? uppercase(ARGS[3]) : "GSA"
scen in ("base", "benefit", "jobloss", "community") || error("SCENARIO must be base, benefit, jobloss or community, got $scen")
cfg in ("G", "GA", "GS", "GSA") || error("CFG must be one of G GA GS GSA, got $cfg")
hasS = occursin('S', cfg); hasA = occursin('A', cfg)
BENEFIT_RISE = 0.10          # the entitled benefit
JOBLOSS_RISE = 0.25          # the chance of losing one's job
COMMUNITY_CUT = 0.10         # the community fabric omega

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
elseif scen == "community"
    hasS || error("the community scenario needs S: without belonging, omega does nothing (CFG $cfg)")
    cb.omega isa Real || error("omega is not a scalar (", typeof(cb.omega), "): the community scenario cuts a scalar")
    c = SAGEConfig(cb; omega = (1 - COMMUNITY_CUT) * cb.omega, floor_tax_given = F0)      # the budget is untouched, so ui_gap stays 0
else
    c1 = SAGEConfig(cb; delta = ntuple(g -> (1 + JOBLOSS_RISE) * cb.delta[g], 2), floor_tax_given = F0)
    need = ui_only_tax_of(c1)
    c = SAGEConfig(c1; lumptax = cb.lumptax + UI0 - need)          # the households pay the baseline's total
    global ui_gap = need - UI0
end
say(@sprintf("%s %s, scenario %s | dread %s, search %s | insurance tax held %.6f, floor tax held %.6f, lump sum %.6f", code, cfg, scen,
             hasA ? string(c.dread_mode) : "off", (hasA && c.search) ? "on" : "off", UI0, F0, c.lumptax))
scen == "benefit" && say(@sprintf("  entitled benefit by quarter %s -> %s", string(round.(cb.rrU_vec, digits = 4)), string(round.(c.rrU_vec, digits = 4))))
scen == "community" && say(@sprintf("  community fabric omega %.4f -> %.4f", cb.omega, c.omega))
scen == "jobloss" && say(@sprintf("  job loss by cell (a quarter) %s -> %s; the insurance would need %.6f against %.6f held", string(round.(cb.delta, digits = 6)),
                                  string(round.(c.delta, digits = 6)), ui_only_tax_of(c), UI0))

# one economy, solved once (no poverty thresholds: the account does not use them), as wellbeing_account.jl does
r = _solve(c, nothing; disk = false, any_thresholds = true)
t = account_terms(code, cfg, c, r, true)

print_scenario_results(code, cfg, scen, c, r, t, UI0, F0, ui_gap)
say("DONE")
