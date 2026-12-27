# The fall on job loss in the calibrated quarterly economy, measured as INSEE working paper 2024-23 (Bonnet, Le Grand,
# Olivia, Ragot and Wilner) measures it: households that lose a job and stay in insured unemployment at least six
# months, their consumption and disposable income in months 0 to 2 and 3 to 5 (the first and second quarter out of
# work) against the last quarter in work, overall and by quartile of liquid wealth held before the loss. Nothing is
# fitted. The cohort logic is that of the fall as Kolsrud and co-authors measure it (agency_shock.jl, part 2), with the
# pre-loss asset node kept through the cohort.
#
#   A: every entrant (from work into the first quarter out of work).
#   B: those of A still in insured unemployment in the second quarter; every sum, the earlier quarters' included, is
#      weighted by that survival probability, which depends on assets where search is on.
#
# The quartiles are cut twice: on wealth at the start of the last quarter in work, and on wealth at its end, which is
# what the household carries out of the job. The first sort picks out households rebuilding or running down a buffer in
# that quarter, so their pre-loss spending is off its usual level and the gradient by wealth is partly mean reversion.
#
# Disposable income: labour income after tax and subsidy, plus transfers and benefits, plus the means-tested floor's
# top-up, less the lump tax, averaged over the participation choice; wealth and interest are left out. Consumption is
# spending (p.pc times real consumption), so that the pass-through is euro for euro.
#
# CHECK: the model's fall in quarter 1, in quarter 2 and as Kolsrud measure it, from the sums here, against the same
# three from the standard summary (agency_summary's kolmass on the same solved problems); an error above 1e-6.
#
#   julia --project=scripts/run_env scripts/probe_v2_job_loss_six_months.jl CODE CFG [smoke]
#
# CFG is G or GA (GA with SAGE_DREAD_CHOICE=1, as its calibration). `smoke` takes very small grids, to run the script
# end to end: the values then mean nothing, though the check must still pass.
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf

# one household problem: by pre-loss asset node, A's five sums and B's seven, and the standard summary's five
@everywhere function job_loss_sums(p, sol)
    a = sol.a; λ = sol.lambda; P1 = sol.P1; na = length(a)
    z, Π = SAGEBewley.income_process(p); ns = length(z); stv = stypes(p); empv = stv .== :E
    spend = zeros(na, ns); yd = zeros(na, ns)
    for s in 1:ns, i in 1:na, d in (0, 1)
        w = d == 1 ? P1[i, s] : 1 - P1[i, s]; w <= 0 && continue
        lab = (1 + p.subsidy) * p.α[s] * sol.e_d[d+1][i, s] * z[s] * p.Z; tr = transfer_at(p, s)
        x = p.R * a[i] + lab - p.lumptax + net_participation(p, p.α[s], z[s]) * d + tr
        top = floor_transfer(p, x)
        spend[i, s] += w * (x + top - sol.a_d[d+1][i, s])          # p.pc times real consumption
        yd[i, s] += w * (lab + tr + top - p.lumptax)
    end
    # the step over a quarter with the search chosen, as agency_shock.jl
    srch = !isempty(p.search_k) && hasproperty(sol, :search_xs) && !isempty(sol.search_xs)
    Pf = Π; Ps = Π
    if srch
        emp = isemp(p); Pf = copy(Π); Ps = copy(Π)
        for s in 1:ns
            p.search_k[s] > 0 || continue
            r = Π[s, :] .* emp; f = sum(r); Pf[s, :] = r ./ f; Ps[s, :] = (Π[s, :] .- r) ./ (1 - f)
        end
    end
    nzr = [findall(Π[s, :] .> 0) for s in 1:ns]
    function step!(f, i, s)
        for d in (0, 1)
            w = d == 1 ? P1[i, s] : 1 - P1[i, s]; w <= 0 && continue
            ap = sol.a_d[d+1][i, s]
            k = clamp(searchsortedlast(a, ap), 1, na - 1); wk = clamp((a[k+1] - ap) / (a[k+1] - a[k]), 0.0, 1.0)
            pw = (srch && p.search_k[s] > 0) ?
                 SAGEBewley.interp_lin(a, view(sol.search_xs, :, s), ap) * (isempty(p.search_lam) ? 1.0 : p.search_lam[s]) : NaN
            for s2 in nzr[s]
                pr = isnan(pw) ? Π[s, s2] : pw * Pf[s, s2] + (1 - pw) * Ps[s, s2]
                pr > 0 && f(w * pr, k, wk, s2)
            end
        end
    end
    dur = isempty(p.dur) ? zeros(Int, ns) : p.dur
    U1 = [stv[s] === :U && dur[s] == 1 for s in 1:ns]; U2 = [stv[s] === :U && dur[s] == 2 for s in 1:ns]
    (any(U1) && any(U2)) || error("no first and second quarter of insured unemployment in the state space")
    A = zeros(na, 5)      # mass, pre-loss spending, pre-loss income, quarter-1 spending, quarter-1 income
    B = zeros(na, 7)      # mass, pre-loss spending and income, quarter-1 spending and income, quarter-2 spending and income
    E = zeros(na, 7)      # as B, by the node of wealth at the end of the last quarter in work
    for s in 1:ns
        empv[s] || continue
        for i in 1:na
            m = λ[i, s]; m <= 0 && continue
            c0 = spend[i, s]; y0 = yd[i, s]
            step!(i, s) do q, k, wk, s2
                U1[s2] || return
                for (j, wj) in ((k, wk), (k + 1, 1 - wk))
                    mm = m * q * wj; mm > 0 || continue
                    c1 = spend[j, s2]; y1 = yd[j, s2]
                    A[i, 1] += mm; A[i, 2] += mm * c0; A[i, 3] += mm * y0; A[i, 4] += mm * c1; A[i, 5] += mm * y1
                    step!(j, s2) do q2, k2, wk2, s3
                        U2[s3] || return
                        n = mm * q2
                        c2 = wk2 * spend[k2, s3] + (1 - wk2) * spend[k2+1, s3]
                        y2 = wk2 * yd[k2, s3] + (1 - wk2) * yd[k2+1, s3]
                        for (M, r) in ((B, i), (E, j))
                            M[r, 1] += n; M[r, 2] += n * c0; M[r, 3] += n * y0; M[r, 4] += n * c1; M[r, 5] += n * y1
                            M[r, 6] += n * c2; M[r, 7] += n * y2
                        end
                    end
                end
            end
        end
    end
    (A = A, B = B, E = E, a = collect(a), K = agency_summary(p, sol).kolmass[1:5])
end

length(ARGS) >= 2 || error("usage: CODE CFG [smoke]")
code, cfg = uppercase(ARGS[1]), uppercase(ARGS[2])
cfg in ("G", "GA") || error("CFG is G or GA")
const SMOKE = length(ARGS) >= 3 && ARGS[3] == "smoke"

c = SMOKE ? SAGEConfig(quarterly_calibrated(code, cfg; nz = 3); na = 40, ne = 12, n_eps = 1) : quarterly_calibrated(code, cfg)
# the same problems, parameters and weights as `_solve` with S off
c = floor_effort(c); cs = cells_of(c); _, bw = betas_by_cell(c)
cT = SAGEConfig(c; lumptax = c.lumptax + ui_tax_of(c))
jobs = [(g, k, p) for g in 1:2 for (k, p) in enumerate(params_of(cT, cs[g]))]
@printf("%s %s%s: %d household problems, %d asset nodes, search %s\n", code, cfg, SMOKE ? " (smoke: values meaningless)" : "",
        length(jobs), c.na, c.search ? "on" : "off"); flush(stdout)
θ = c.theta
res = pmap(jobs) do (g, k, p0)
    p = update(p0; social_strength = 0.0)
    job_loss_sums(p, solve_participation_logit(p, 1.0; theta = θ, full = true))
end

grid = res[1].a
all(r -> r.a == grid, res) || error("the asset grids differ between household problems")
wts = [cs[g].share * bw[g][k] for (g, k, p) in jobs]
A = sum(wts[n] .* res[n].A for n in eachindex(jobs))
B = sum(wts[n] .* res[n].B for n in eachindex(jobs))
K = sum(wts[n] .* res[n].K for n in eachindex(jobs))
E = sum(wts[n] .* res[n].E for n in eachindex(jobs))
maximum(abs.(sum(E, dims = 1) .- sum(B, dims = 1))) <= 1e-12 || error("the two sorts do not hold the same stayers")

# ------------------------------------------------------------------ 1. CHECK
SA = vec(sum(A, dims = 1)); SB = vec(sum(B, dims = 1))
kolsrud(n, c0, c1, m2, c2) = (s2 = m2 / n; 1 - (13 * c1 / n + 7 * s2 * c2 / m2) / ((13 + 7 * s2) * (c0 / n)))
mine = (fall_q1 = 1 - SA[4] / SA[2], fall_q2 = 1 - (SB[6] / SB[1]) / (SA[2] / SA[1]), fall_kolsrud = kolsrud(SA[1], SA[2], SA[4], SB[1], SB[6]))
std = (fall_q1 = 1 - K[3] / K[2], fall_q2 = 1 - (K[5] / K[4]) / (K[2] / K[1]), fall_kolsrud = kolsrud(K[1], K[2], K[3], K[4], K[5]))
println("\n1. CHECK (here | standard summary)")
for f in keys(mine)
    @printf("  %-13s %.10f | %.10f\n", f, mine[f], std[f])
    @printf("res,%s,%s,check,%s,%.10f,%.10f\n", code, cfg, f, mine[f], std[f])
end
dmax = maximum(abs(mine[f] - std[f]) for f in keys(mine))
@printf("  largest absolute difference %.3e\n", dmax)
@printf("res,%s,%s,check,largest_difference,%.3e\n", code, cfg, dmax)
dmax <= 1e-6 || error("CHECK failed: the sums here do not reproduce the standard summary")

# ------------------------------------------------------------------ 2. and 3. B
"Falls and pass-through from B's seven sums (quarter 1, quarter 2, six months)."
function falls(S)
    c0, y0 = S[2], S[3]
    c = (S[4], S[6], (S[4] + S[6]) / 2); y = (S[5], S[7], (S[5] + S[7]) / 2)
    (income = [1 - v / y0 for v in y], cons = [1 - v / c0 for v in c], pass = [(c0 - c[t]) / (y0 - y[t]) for t in 1:3])
end
line(label, f) = @printf("  %-22s income fall %.4f %.4f %.4f | consumption fall %.4f %.4f %.4f | pass-through %.4f %.4f %.4f\n",
                         label, f.income..., f.cons..., f.pass...)
reswrite(item, f) = @printf("res,%s,%s,%s,income_fall,%.6f,%.6f,%.6f,cons_fall,%.6f,%.6f,%.6f,pass_through,%.6f,%.6f,%.6f\n",
                            code, cfg, item, f.income..., f.cons..., f.pass...)
println("\n2. Stayers of six months (B), against their own last quarter in work: quarter 1, quarter 2, six months")
F = falls(SB); share = SB[1] / SA[1]
line("all stayers", F); @printf("  share of entrants still in insured unemployment in quarter 2: %.4f\n", share)
reswrite("overall", F); @printf("res,%s,%s,overall,survival,%.6f\n", code, cfg, share)

@printf("  spending over disposable income in the last quarter in work: %.4f\n", SB[2] / SB[3])
@printf("res,%s,%s,overall,spending_over_income_before,%.6f\n", code, cfg, SB[2] / SB[3])

println("\n3. By quartile of liquid wealth among the stayers (mean wealth over quarterly pre-loss income)")
for (B, tag, words) in ((B, "", "at the start of the last quarter in work"), (E, "end_", "at the end of the last quarter in work"))
    println("  wealth ", words)
    let cum = 0.0, na = length(grid), Q = zeros(4, 7), W = zeros(4)
        for i in 1:na
            m = B[i, 1]; m > 0 || continue
            lo, hi = cum, cum + m; cum = hi
            for q in 1:4
                f = max(0.0, min(hi, q * SB[1] / 4) - max(lo, (q - 1) * SB[1] / 4)) / m
                f > 0 || continue
                Q[q, :] .+= f .* B[i, :]; W[q] += f * m * grid[i]
            end
        end
        for q in 1:4
            abs(Q[q, 1] - SB[1] / 4) <= 1e-9 * SB[1] || error("quartile $q does not hold a quarter of the stayers")
            Fq = falls(Q[q, :]); wy = W[q] / Q[q, 3]
            line("quartile $q (w/y $(round(wy, digits = 3)))", Fq)
            reswrite("$(tag)quartile$q", Fq); @printf("res,%s,%s,%squartile%d,wealth_over_quarterly_income,%.6f\n", code, cfg, tag, q, wy)
            @printf("    spending over income before %.4f\n", Q[q, 2] / Q[q, 3])
            @printf("res,%s,%s,%squartile%d,spending_over_income_before,%.6f\n", code, cfg, tag, q, Q[q, 2] / Q[q, 3])
        end
    end
end

# ------------------------------------------------------------------ 4. the study (France)
if code == "FR"
    y0, c0 = 2054.0, 1907.0
    dy = [-863.1, -647.6, -573.4, -556.9, -578.9, -628.9]; dc = [-37.09, -191.8, -205.9, -273.0, -297.8, -283.8]
    spans = (1:3, 4:6, 1:6); mean_(v) = sum(v) / length(v)
    inc = [-mean_(dy[r]) / y0 for r in spans]; con = [-mean_(dc[r]) / c0 for r in spans]
    pass = [sum(dc[r]) / sum(dy[r]) for r in spans]; passm = [mean_(dc[r] ./ dy[r]) for r in spans]
    println("\n4. INSEE working paper 2024-23, Table 3 (France): quarter 1, quarter 2, six months")
    line("study", (income = inc, cons = con, pass = pass))
    @printf("  pass-through as the study's mean of monthly ratios: %.4f %.4f %.4f\n", passm...)
    @printf("  by liquidity quartile, as the study reports it: bottom %.2f, top %.2f, all %.2f\n", 0.56, 0.19, 0.36)
    reswrite("study", (income = inc, cons = con, pass = pass))
    @printf("res,%s,%s,study,pass_through_monthly_ratios,%.6f,%.6f,%.6f\n", code, cfg, passm...)
    @printf("res,%s,%s,study,pass_through_by_liquidity,bottom,0.56,top,0.19,all,0.36\n", code, cfg)
end
println("DONE")
