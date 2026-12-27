# The change in dread under the two lasting changes of scenario_wellbeing.jl (job loss up 25 per cent, benefits up 10 per
# cent), at the model's own fall in consumption on job loss and with that fall shrunk to the Swedish register estimate of
# Kolsrud, Landais, Nilsson and Spinnewijn (2018), 0.044 over the first 20 weeks. dread_rescaled.jl does this for the
# baseline only. k* = 0.044 / the BASELINE's fall is held in all three economies, so the scenario moves the gap between
# next year's states and k shrinks what is left of it by the same factor.
#
#   SAGE_DREAD_CHOICE=1 julia --project=scripts/run_env scripts/dread_rescaled_scenarios.jl CODE [ECONOMY KSTAR]
#
# With ECONOMY `all` every economy runs at the KSTAR given, for another benchmark than the Swedish one: the French bank
# account study's fall over six months out of work (0.1127, INSEE working paper 2024-23) over the model's own on the same
# measure (probe_v2_job_loss_six_months.jl).
#
# With CODE alone the three economies run one after the other. France runs out of memory that way on a 16 GB runner, so
# ECONOMY (base, jobloss or benefit) runs one of them, with KSTAR the k* wanted. A KSTAR given is used for the
# baseline too, and `nan` has the baseline compute the Swedish one. The changes are then the differences of the levels
# printed by the separate runs.
#
# As in dread_rescaled.jl, households' choices are those of the full-dread solution and only the measured term is
# rescaled: a measurement sensitivity, not a re-calibration. G+A only (with S the solution keeps no per-asset policies).
# The scenario economies are built as in scenario_wellbeing.jl: the baseline's taxes and job hours are held.
# At k = 1 each economy must reproduce the account's own dread (account_terms), or the run stops.
include(joinpath(@__DIR__, "modular_workers.jl"))
include(joinpath(@__DIR__, "wellbeing_terms.jl"))
using Printf
length(ARGS) in (1, 3) || error("usage: dread_rescaled_scenarios.jl CODE [ECONOMY KSTAR]")
code = uppercase(ARGS[1]); cfg = "GA"
get(ENV, "SAGE_DREAD_CHOICE", "0") == "1" || error("set SAGE_DREAD_CHOICE=1, as the published scenarios do")
say(x...) = (println(x...); flush(stdout))
res(k, v) = say("RESULT ", k, " ", v isa Real ? repr(Float64(v)) : v)
const BENCH = 0.044

@everywhere function dread_job(job, theta, ks)
    p = update(job[2]; social_strength = 0.0)
    (dread_weight(p) > 0 && !isempty(p.dread_q)) || error("no dread in this economy: nothing to rescale")
    s = solve_participation_logit(p, 1.0; theta = theta, full = true)
    cs0 = cell_summary(p, s; thresholds = nothing)
    [merge(cs0, agency_summary(update(p; dread_lo = p.dread_hi .- k .* (p.dread_hi .- p.dread_lo)), s)) for k in ks]
end

# dread in points per head, by status, at each k (the formulas of account_terms)
function dread_at_k(c, r, ks)
    cs = cells_of(c); bs, bw = betas_by_cell(c); nb = length(bw[1])
    cT = SAGEConfig(c; lumptax = c.lumptax + ui_tax_of(c))
    jobs = [(g, p0) for g in 1:2 for p0 in params_of(cT, cs[g])]
    out = pmap(dread_job, jobs, fill(c.theta, length(jobs)), fill(ks, length(jobs)))
    emp0 = c.unemployed_ratio === nothing ? nothing : employment_mask(c)
    emp = r.employed
    map(eachindex(ks)) do ik
        P = [collapse_all([o[ik] for o in out[(g-1)*nb+1:g*nb]], bw[g]) for g in 1:2]
        emp0 === nothing || (P = map(x -> impose_unemployed_ratio([x], emp0, c.unemployed_ratio)[1], P))
        msum(f, mk) = sum(cs[g].share * sum(getfield(P[g], f)[mk]) for g in 1:2)
        all_ = trues(length(emp)); m = msum(:mass, all_); shE = msum(:mass, emp) / m
        xE = msum(:xmass, emp) / msum(:mass, emp); xO = msum(:xmass, .!emp) / msum(:mass, .!emp)
        (total = pts(msum(:xmass, all_) / m), in_work = shE * pts(xE), out_of_work = (1 - shE) * pts(xO))
    end
end

cb = floor_effort(quarterly_calibrated(code, cfg))
UI0 = ui_only_tax_of(cb); F0 = floor_tax_of(cb)
c1 = SAGEConfig(cb; delta = ntuple(g -> 1.25 * cb.delta[g], 2), floor_tax_given = F0)
economies = [("base", cb),
             ("jobloss", SAGEConfig(c1; lumptax = cb.lumptax + UI0 - ui_only_tax_of(c1))),
             ("benefit", SAGEConfig(cb; rrU_vec = 1.10 .* cb.rrU_vec, floor_tax_given = F0))]

if length(ARGS) == 3 && ARGS[2] != "all"
    filter!(e -> e[1] == ARGS[2], economies)
    isempty(economies) && error("ECONOMY must be base, jobloss, benefit or all, got $(ARGS[2])")
end

function run_all(code, cfg, economies, kstar)
    base = nothing
    for (name, c) in economies
        r = _solve(c, nothing; disk = false, any_thresholds = true)
        t = account_terms(code, cfg, c, r, true)
        res("$(name)_fall_on_job_loss", r.fall_kolsrud)
        if name == "base" && isnan(kstar)
            kstar = BENCH / r.fall_kolsrud
            isfinite(kstar) || error("no k*: the baseline's fall on job loss is $(r.fall_kolsrud)")
        end
        name == "base" && res("k_star", kstar)
        @everywhere GC.gc()
        d = dread_at_k(c, r, [1.0, 0.5, kstar])
        for (key, f) in (("dread", :total), ("dread_in_work", :in_work), ("dread_out_of_work", :out_of_work))
            own = only(p for (kk, _, p, _, _) in t.rows if kk == key)
            gap = getfield(d[1], f) - own
            res("$(name)_check_$(key)", gap)
            abs(gap) < 1e-4 || error("$name: $key at k = 1 is off the account's own by $gap")
        end
        name == "base" && (base = d)
        for (ik, tag) in enumerate(("k1", "k0p5", "kstar")), f in (:total, :in_work, :out_of_work)
            v = getfield(d[ik], f)
            res("$(name)_$(tag)_$(f)", v)
            base === nothing || name == "base" || res("$(name)_$(tag)_$(f)_change", v - getfield(base[ik], f))
        end
    end
end
res("code", code); res("cfg", cfg); res("dread_mode", string(cb.dread_mode))
run_all(code, cfg, economies, length(ARGS) == 3 ? parse(Float64, ARGS[3]) : NaN)
say("DONE")
