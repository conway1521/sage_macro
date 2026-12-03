# The wellbeing account of version 1 (phase 1 of ROADMAP.md; DIMENSIONS_SPEC.md, "Phase 1 scope"): what each
# dimension's own utility term is worth, per head and per year, in life-satisfaction points (WELLBYs) and as a
# share of consumption, on one solved economy. The weights across dimensions are not here (phase 5).
#
# One bridge for every term, the Green Book's (HM Treasury 2021; data/EVIDENCE_WELLBY.md): a share x of
# consumption lost is worth beta_Y ln(1 - x) points, beta_Y = 1.96105, and a gap of g points is worth the share
# 1 - exp(-g / beta_Y). Terms from the model are turned into points, terms from the evidence into shares. A model
# term is averaged over households as a share of consumption first and converted once, at that mean.
#
#   A, dread of losing work (in choices with SAGE_DREAD_CHOICE=1): the model's consumption equivalent among those
#      in work (`dread_cost_E`), times the share in work.
#   A, the cost of job search: the model's consumption equivalent among those out of work (`search_cost_out`).
#   A, being out of work beyond the income lost (decided by the user, 16 October: in wellbeing only, not in
#      choices; V3_START.md section 106): the share out of work times the ESS gap at the same income decile
#      (data/validation/ess_life_satisfaction.csv), with the within-person estimates for Germany below it
#      (Clark, Knabe and Rätzel, working paper: about 0.8 for men and women together) as the low end.
#   S, taking part: the model's participation rate times the fixed-effects effect of volunteering, 0.055 to
#      0.081 points (Meier and Stutzer 2008, Economica, Table 2), a transfer from Germany.
#   E, air quality: population-weighted PM2.5 (OECD, data/environment/oecd_pm25_tl2.csv, latest year) above the
#      WHO guideline of 5 micrograms (WHO 2021, a stated reference level), valued at 0.3% to 0.8% of income per
#      microgram (Menz and Welsch 2010, applied to PM2.5, a stated transfer); the national figure and the range
#      across TL2 regions. Households do not move in version 1, so this term changes no choice.
#   E, commuting: in households' choices only within the time cost of each unit of work. Version 1 shows Stutzer and
#      Frey's (2008) 0.20 points per hour each way as a check on its size. The quarterly account (wellbeing_terms.jl) reports
#      it as its own row of experienced wellbeing at the published fixed-effects estimate, an upper bound, which enters no
#      welfare measure, so nothing is counted twice.
#
# Version 2 (third argument `q`, V3_START.md section 136): the calibrated quarterly economy (`quarterly_calibrated`),
# solved once (no poverty thresholds, which the account does not use; a second pass would rebuild S's families). The
# model's terms are shares of consumption, so they read the same at a quarterly period.
#
#   julia --project=scripts/run_env scripts/wellbeing_account.jl CODE [CFG] [q] [dh1]        (CFG: G GA GS GSA; default GSA)
# dh1 (the methods review of 27 October): dread of the coming QUARTER's lottery instead of the year's (dread_horizon 1,
# SAGE_DREAD_HORIZON), every parameter held: a sensitivity of the dread term's horizon, not a calibration.
"dh1" in ARGS && (ENV["SAGE_DREAD_HORIZON"] = "1")
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf
code = uppercase(ARGS[1]); cfg = length(ARGS) >= 2 ? uppercase(ARGS[2]) : "GSA"; Q = length(ARGS) >= 3 && ARGS[3] == "q"
include(joinpath(@__DIR__, "wellbeing_terms.jl"))      # the bridge, the data readers and `account_terms` (shared with scenario_wellbeing.jl)

hasS = occursin('S', cfg); hasA = occursin('A', cfg)
c = Q ? quarterly_calibrated(code, cfg) : country_config(code; config = cfg, v3 = :v5m, S = hasS, A = hasA)
say(x...) = (println(x...); flush(stdout))
say(@sprintf("%s %s%s | dread %s, search %s", code, cfg, Q ? " (version 2, quarterly)" : "", hasA ? string(c.dread_mode) : "off", (hasA && c.search) ? "on" : "off"))
r = Q ? _solve(c, nothing; disk = false, any_thresholds = true) : solve_economy(c; cache = false)
t = account_terms(code, cfg, c, r, Q)
u = t.u; uN = t.uN; rows = [(x[2], x[3], x[4], x[5]) for x in t.rows]
Q && say(@sprintf("  out of work %.4f, of which inactive (N) %.4f: the out-of-work term uses the unemployed, %.4f", t.uOut, uN, t.uOut - uN))
say(@sprintf("  out of work %.4f; taking part %.4f; consumption per head %.4f; mean income %.4f", u, r.rate, r.consumption, r.mean_income))
hasA && c.search && !Q && say(@sprintf("  search: the chance of finding work chosen, first year %.4f, beyond %.4f (measured %.3f; %.3f %.3f by cell)", r.search_UL..., c.f_find, c.f_long...))
hasA && c.search && Q && say("  search: the chance of finding work chosen by period of the spell, by cell: ", string(round.(r.search_exit[1], digits = 3)), " ", string(round.(r.search_exit[2], digits = 3)))
hasS && say(@sprintf("  S, the model's own belonging: %.4f of consumption per head (%.4f points), %.4f per participant (%.3f points a participant)",
                     t.xb, -pts(t.xb), t.xb / r.rate, -pts(min(t.xb / r.rate, 0.99))))
say("\nper head and year           points    share of consumption   note")
for (t, p, s, n) in rows
    say(@sprintf("  %-30s %+8.4f   %8.4f               %s", t, p, s, n))
end
cm = commute_minutes(code)
say(@sprintf("\n  check, not added: commuting %.1f minutes one way (Eurostat lfso_19plwk28, by type of place weighted), which at 0.20 points an hour (Stutzer and Frey 2008) would be %.4f points per head in work", cm, -0.20 * cm / 60))
say(@sprintf("  welfare parts in the model's utility (per head, lifetime): consumption %.3f, time %.3f, belonging %.4f, dread %.4f, search %.4f",
             r.welfare.Vc, r.welfare.Ve, r.welfare.Vb, r.welfare.Vd, r.welfare.Vk))
say("  (the terms are not summed: weights across dimensions are phase 5's)")
println("DONE")
