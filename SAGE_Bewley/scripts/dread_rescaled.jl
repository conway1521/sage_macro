# A measurement-only sensitivity for dread. The model's fall in consumption on job loss (`fall_kolsrud`, the statistic
# scenario_wellbeing.jl prints) is four to five times the Swedish register estimate of Kolsrud, Landais, Nilsson and
# Spinnewijn (2018), 0.044 over the first 20 weeks (paper/sage_v2_note.md). Dread is priced on the resource gap between
# next year's states, cost = dread * q (1 - q) * [u(R a' + hi) - u(R a' + lo)] (`dread_at`, proto_participation_core.jl),
# so a gap that is too wide in the model may overstate the dread term. This script solves the baseline ONCE for its
# policies and distribution, then recomputes the dread account term with the gap shrunk, lo -> hi - k (hi - lo), for
# k = 1 (the baseline), 0.5 and k* = 0.044 / fall_kolsrud, and prints the term in points per head and year and the
# consumption shares of those in work (xE) and out of work (xO).
#
#   SAGE_DREAD_CHOICE=1 julia --project=scripts/run_env scripts/dread_rescaled.jl CODE [CFG]
#
#   CODE  FR, DE or IT
#   CFG   GA by default (G+A without belonging). Configurations with S are refused: their response families keep no
#         per-asset policies in the pooled summaries, and the household problems are not re-solved here for S.
#
# Run time: the baseline solve of scenario_wellbeing.jl (account_terms needs it), plus one more pass of the household
# problems to keep their policies (GA, minutes); the dread recomputation itself is cheap.
#
# HOW. The solved economy `r` keeps only sums over assets by state (`pooled`), not the policies, and the dread
# consumption equivalent is nonlinear in them (agency_summary, agency_shock.jl lines 95 to 103: xmass). So the household
# problems are solved again exactly as `_solve` does for an economy without S (sage_modular.jl, the else branch), the
# policies are kept for the pass, and `agency_summary` is called with `dread_lo` replaced. Everything else (cell_summary,
# the pooling, the participation rule) is left as it was, and the account's formulas for xall, xE, xO and the points are
# those of `account_terms` (wellbeing_terms.jl lines 82 to 87). k = 1 must reproduce the baseline term (printed, with the
# difference).
#
# NOTE ON CHOICES. If dread enters choices (SAGE_DREAD_CHOICE=1, dread_mode :behaviour), the policies held here are the
# FULL-dread solution: households chose their saving facing the full gap, and only the measured term is rescaled. A
# household solved under the smaller gap would save differently. The numbers are a measurement sensitivity, not a
# re-calibration.
include(joinpath(@__DIR__, "modular_workers.jl"))
include(joinpath(@__DIR__, "wellbeing_terms.jl"))
using Printf
length(ARGS) >= 1 || error("usage: dread_rescaled.jl CODE [CFG]")
code = uppercase(ARGS[1]); cfg = length(ARGS) >= 2 ? uppercase(ARGS[2]) : "GA"
cfg in ("G", "GA") || error("CFG must be GA (or G, which has no dread), got $cfg: S is not supported here")
occursin('A', cfg) || error("the baseline has no dread without A: use CFG GA")
say(x...) = (println(x...); flush(stdout))
res(k, v::Real) = say("RESULT ", k, " ", Float64(v) |> repr)
res(k, v) = say("RESULT ", k, " ", v)
BENCH = 0.044                # Kolsrud et al. (2018), first 20 weeks

get(ENV, "SAGE_DREAD_CHOICE", "0") != "1" && say("NOTE: SAGE_DREAD_CHOICE is not 1: dread is in wellbeing only where the calibration file has it in choices too")
cb = floor_effort(quarterly_calibrated(code, cfg))
r = _solve(cb, nothing; disk = false, any_thresholds = true)
t = account_terms(code, cfg, cb, r, true)
fall = r.fall_kolsrud
isnan(fall) && error("the model's fall on job loss is NaN: no k* can be formed")
kstar = BENCH / fall
res("code", code); res("cfg", cfg); res("dread_mode", string(cb.dread_mode))
res("model_fall_on_job_loss", fall); res("benchmark_fall", BENCH); res("k_star", kstar)
kstar > 1 && say("NOTE: k* exceeds 1, the model's fall is already below the benchmark; k* is printed as it is")

# the household problems again, as `_solve` does without S, keeping nothing but the summaries for each k
c = cb; cs = cells_of(c); bs, bw = betas_by_cell(c)
T = c.lumptax + ui_tax_of(c); cfgT = SAGEConfig(c; lumptax = T)
c.S && error("S is on: not supported")
jobs = [(g, p0) for g in 1:2 for p0 in params_of(cfgT, cs[g])]
ks = [1.0, 0.5, kstar]
@everywhere function dread_job(job, theta, ks)
    p = update(job[2]; social_strength = 0.0)
    (dread_weight(p) > 0 && !isempty(p.dread_q)) || error("no dread in this economy: nothing to rescale")
    s = solve_participation_logit(p, 1.0; theta = theta, full = true)
    cs0 = cell_summary(p, s; thresholds = nothing)
    [merge(cs0, agency_summary(update(p; dread_lo = p.dread_hi .- k .* (p.dread_hi .- p.dread_lo)), s)) for k in ks]
end
out = pmap(dread_job, jobs, fill(c.theta, length(jobs)), fill(ks, length(jobs)))
nb = length(bw[1])

emp0 = c.unemployed_ratio === nothing ? nothing : employment_mask(c)
emp = r.employed
for (ik, k) in enumerate(ks)
    pooled = [collapse_all([o[ik] for o in out[(g-1)*nb+1:g*nb]], bw[g]) for g in 1:2]
    emp0 === nothing || (pooled = map(P -> impose_unemployed_ratio([P], emp0, c.unemployed_ratio)[1], pooled))
    msum(f, mk) = sum(cs[g].share * sum(getfield(pooled[g], f)[mk]) for g in 1:2)          # as account_terms
    xall = msum(:xmass, trues(length(emp))) / msum(:mass, trues(length(emp)))
    xE = msum(:xmass, emp) / msum(:mass, emp); xO = msum(:xmass, .!emp) / msum(:mass, .!emp)
    tag = ik == 1 ? "k1" : ik == 2 ? "k0p5" : "kstar"
    res("$(tag)_k", k); res("$(tag)_dread_points", pts(xall)); res("$(tag)_dread_share", xall)
    res("$(tag)_dread_ce_in_work", xE); res("$(tag)_dread_ce_out_of_work", xO)
    if ik == 1                                   # the check: k = 1 is the baseline's term
        base = only(p for (kk, _, p, _, _) in t.rows if kk == "dread")
        res("baseline_dread_points", base); res("baseline_dread_ce_in_work", t.xE); res("baseline_dread_ce_out_of_work", t.xO)
        res("check_k1_minus_baseline_points", pts(xall) - base)
        res("check_k1_minus_baseline_xE", xE - t.xE); res("check_k1_minus_baseline_xO", xO - t.xO)
    end
end
say("DONE")
