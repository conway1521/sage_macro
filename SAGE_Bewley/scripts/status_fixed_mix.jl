# Is the rise in welfare "out of work today" under the job-loss scenario a composition effect? scenario_diff.py
# averages each economy over its OWN population in a status, so when more people are recent job losers (and fewer are
# long-term out of work or inactive) the status average moves without anyone being better off. This script solves the
# baseline and the job-loss economy (the scenario built exactly as scenario_wellbeing.jl builds it) and, for each status,
# prints the scenario's value function weighted by the BASELINE's mass in each chain state and cell, beside the two
# usual averages, with the consumption equivalents of the differences.
#
#   julia --project=scripts/run_env scripts/status_fixed_mix.jl CODE [CFG]
#
#   CODE  FR, DE or IT
#   CFG   GA by default (G, GS and GSA also work; the S ones are as slow as scenario_wellbeing.jl)
#
# Run time: two economy solves, so twice a GA run of scenario_wellbeing.jl (minutes for GA, hours with S).
#
# WHAT THE FIXED MIX HOLDS FIXED. The economies share one state grid: the labour chain's states (employed, the quarters of
# the entitled spell U_1 .. U_nU, long-term L, inactive N) times the two education cells, the same in both economies
# because the job-loss shock changes delta and the lump sum, not the chain's labels (checked below: the assets grid, the
# employed mask, the state types and the cell shares must agree, or the script stops). The reporting layer keeps value
# only as sums over assets within a (cell, state), `pooled[g].vmass[s]`, so the fixed mix is over (cell, state) pairs:
#     E[V_scen | status, base mix] = sum over (g, s) in status of share_g * mass_base[g][s] * Vbar_scen[g][s] / sum of the same weights,
# with Vbar_scen[g][s] = vmass_scen[g][s] / mass_scen[g][s], the scenario's average value in that cell and state over the
# scenario's own distribution of assets within it. The distribution over assets WITHIN a state is therefore the scenario's:
# only the mix across chain states (for instance recent job losers against the long-term out of work) is held at the
# baseline's. A full asset-level reweighting would need the solved value function, which the reporting layer does not keep.
#
# CONSUMPTION EQUIVALENT. scenario_diff.py's `ce(dw, vc, gamma) = (1 + dw / vc)^(1 / (1 - gamma)) - 1`, with vc the BASELINE's
# consumption part of value for that status (welfare_status*_Vc) and gamma `SAGEBewley.SAGEParams().γ`, as in welfare_ce.
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf
length(ARGS) >= 1 || error("usage: status_fixed_mix.jl CODE [CFG]")
code = uppercase(ARGS[1]); cfg = length(ARGS) >= 2 ? uppercase(ARGS[2]) : "GA"
cfg in ("G", "GA", "GS", "GSA") || error("CFG must be one of G GA GS GSA, got $cfg")
say(x...) = (println(x...); flush(stdout))
res(k, v::Real) = say("RESULT ", k, " ", Float64(v) |> repr)
res(k, v) = say("RESULT ", k, " ", v)
JOBLOSS_RISE = 0.25          # as scenario_wellbeing.jl

# the baseline and the job-loss scenario, built as scenario_wellbeing.jl builds them (its lines for `base` and `jobloss`)
cb = floor_effort(quarterly_calibrated(code, cfg))
UI0 = ui_only_tax_of(cb); F0 = floor_tax_of(cb)
c1 = SAGEConfig(cb; delta = ntuple(g -> (1 + JOBLOSS_RISE) * cb.delta[g], 2), floor_tax_given = F0)
need = ui_only_tax_of(c1)
cs_scen = SAGEConfig(c1; lumptax = cb.lumptax + UI0 - need)          # the households pay the baseline's total
say(@sprintf("%s %s | insurance tax held %.6f, floor tax held %.6f", code, cfg, UI0, F0))

rb = _solve(cb, nothing; disk = false, any_thresholds = true)
rs = _solve(cs_scen, nothing; disk = false, any_thresholds = true)

# the state grid must be the same: the statuses, the cells and the assets grid
cells_b = cells_of(cb); cells_s = cells_of(cs_scen)
stof(c, cells) = stypes(params_of(SAGEConfig(c; effort_mode = :free, tax_mode = :lump, lumptax = 0.0), cells[1])[1])   # as account_terms
stb = stof(cb, cells_b); sts = stof(cs_scen, cells_s)
rb.agrid == rs.agrid || error("the two economies do not share an assets grid")
rb.employed == rs.employed || error("the employed masks differ")
stb == sts || error("the state types differ")
[cc.share for cc in cells_b] == [cc.share for cc in cells_s] || error("the cell shares differ")
all(length(rb.pooled[g].mass) == length(rs.pooled[g].mass) == length(stb) for g in 1:2) || error("the number of chain states differs")
ns = length(stb); sh = [cc.share for cc in cells_b]
res("code", code); res("cfg", cfg); res("n_states", ns)
res("welfare_gamma", SAGEBewley.SAGEParams().γ)
γ = SAGEBewley.SAGEParams().γ
ce(dw, vc) = (x = 1 + dw / vc; x > 0 ? x^(1 / (1 - γ)) - 1 : NaN)             # scenario_diff.py's ce

emp = rb.employed
statuses = [("status1", "in work", emp), ("status2", "out of work", .!emp),
            ("unemployed", "unemployed (U and L)", (stb .=== :U) .| (stb .=== :L)),
            ("inactive", "inactive (N)", stb .=== :N), ("all", "everyone", trues(ns))]
for (key, name, mk) in statuses
    any(mk) || (say("NOTE: no $name states in this economy, skipped"); continue)
    mb = sum(sh[g] * sum(rb.pooled[g].mass[mk]) for g in 1:2)
    ms = sum(sh[g] * sum(rs.pooled[g].mass[mk]) for g in 1:2)
    Vb = sum(sh[g] * sum(rb.pooled[g].vmass[mk]) for g in 1:2) / mb
    Vcb = sum(sh[g] * sum(rb.pooled[g].vcmass[mk]) for g in 1:2) / mb
    Vs_own = sum(sh[g] * sum(rs.pooled[g].vmass[mk]) for g in 1:2) / ms
    # the scenario's average value in each (cell, state), weighted by the baseline's mass there
    num = 0.0
    for g in 1:2, s in findall(mk)
        wb = sh[g] * rb.pooled[g].mass[s]; wb > 0 || continue
        rs.pooled[g].mass[s] > 0 || error("the scenario has no mass in cell $g state $s, which the baseline has: the fixed mix is undefined")
        num += wb * rs.pooled[g].vmass[s] / rs.pooled[g].mass[s]
    end
    Vs_fix = num / mb
    res("$(key)_mass_base", mb); res("$(key)_mass_scen", ms)
    res("$(key)_V_base", Vb); res("$(key)_V_scen_own_mix", Vs_own); res("$(key)_V_scen_base_mix", Vs_fix)
    res("$(key)_Vc_base", Vcb)
    res("$(key)_ce_own_mix", ce(Vs_own - Vb, Vcb))              # scenario_diff.py's "own mix" line
    res("$(key)_ce_fixed_mix", ce(Vs_fix - Vb, Vcb))            # the same with the baseline's mix of chain states
    res("$(key)_ce_composition", ce(Vs_own - Vs_fix, Vcb))      # own mix against fixed mix: the composition part
end
# the own-mix values should reproduce the reporting layer's welfare_status lines
for (g, key) in ((1, "status1"), (2, "status2"))
    res("check_welfare_status$(g)_V_base", rb.welfare.status[g].V); res("check_welfare_status$(g)_V_scen", rs.welfare.status[g].V)
end
say("DONE")
