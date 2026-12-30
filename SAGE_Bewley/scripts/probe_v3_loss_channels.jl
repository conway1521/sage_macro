# Why spending falls too much on job loss: France, G, version 2.1, with saving accounts counted as cash (patience 0.957, gap
# 0.100, run 52056140970, or those v3_refit_inactive.jl passes in SAGE_V3_BETA and SAGE_V3_GAP; written over the runner's own copy of the calibration file). Nothing is fitted.
#
# Every household that loses its job is set against its twin: the same cash carried out of the last quarter in work and the
# same persistent earning power, but still employed. This is the model's counterpart of the control group in Bonnet and
# co-authors (2024), and it does away with sorting on an unusual last quarter in work. The cut in spending has two parts:
#   cash   what an employed household would cut if it had only the unemployed household's resources this quarter,
#   news   the rest: with those same resources, spending is lower because work may not come back for some time.
# Both for the first quarter out of work and for the second (the twin then stays employed), by quartile of cash carried.
#
# VARIANT changes what the unemployed face, to see where the news comes from. The model is solved again, not refitted:
#   base     version 2.1
#   noN      those who would leave unemployment for inactivity go to work instead
#   nocliff  long-term unemployment and inactivity pay the insured benefit
#   both     the two together
#
# CHECK: the falls in quarters 1 and 2 from the sums here against the standard summary (kolmass), to 1e-6. The employed's
# spending must also be one function of resources, whatever the transitory draw (reported, relative to mean spending).
#
#   julia --project=scripts/run_env scripts/probe_v3_loss_channels.jl VARIANT [smoke]
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only: it overwrites calibration_v5q_FR_G.txt in the checkout")
open(joinpath(@__DIR__, "calibration_v5q_FR_G.txt"), "w") do io
    println(io, "# saving accounts counted as cash, run 52056140970 (runner's copy only)\nbeta_annual = $(get(ENV, "SAGE_V3_BETA", "0.957000"))\nbeta_gap_annual = $(get(ENV, "SAGE_V3_GAP", "0.100000"))")
end
if haskey(ENV, "SAGE_V3_WEALTH")         # the runner's own copy: say how far from converged a household problem is when it runs out of iterations
    let f = joinpath(@__DIR__, "egm_core.jl"), t = read(f, String), l = "        (dist < tol || stalled) && break\n"
        length(split(t, l)) == 2 || error("egm_core.jl has changed: the line to extend is not there once")
        write(f, replace(t, l => l * "        it == maxit && println(\"LASTDIST \", dist, \" beta \", p.β, \" floor \", floor_on)\n"))
    end
end
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf
haskey(ENV, "SAGE_V3_WEALTH") && include(joinpath(@__DIR__, "v3_levels_parallel.jl"))
length(ARGS) >= 1 || error("usage: VARIANT [smoke]")
const VARIANT = ARGS[1]
VARIANT in ("base", "noN", "nocliff", "both") || error("VARIANT is base, noN, nocliff or both")
const SMOKE = length(ARGS) >= 2 && ARGS[2] == "smoke"

@everywhere function vary(p, variant)
    st = stypes(p); n = length(st)
    pE = partner_index(p, :E); pU = partner_index(p, :U)
    if variant in ("noN", "both")
        Π = copy(p.Π_override)
        for s in 1:n, s2 in 1:n
            (st[s] in (:U, :L) && st[s2] === :N) || continue
            Π[s, pE[s2]] += Π[s, s2]; Π[s, s2] = 0.0
        end
        p = update(p; Π_override = Π)
    end
    variant in ("nocliff", "both") && (p = update(p; transfer = [st[s] in (:L, :N) ? p.transfer[pU[s]] : p.transfer[s] for s in 1:n]))
    p
end

# columns, by cash carried: 1 mass, 2 cash, 3 pre-loss spending, 4 pre-loss income, then for quarters 1 and 2 (5:9, 10:14)
# the loser's spending, the loser's income, the twin's spending, the twin's income, the employed's spending at the loser's resources
@everywhere function channel_sums(p, sol, nt)
    a = sol.a; λ = sol.lambda; P1 = sol.P1; na = length(a)
    z, Π = SAGEBewley.income_process(p); ns = length(z); st = stypes(p)
    all(isempty(p.search_k) || k == 0 for k in p.search_k) || error("built for configurations without search")
    c = zeros(na, ns); y = zeros(na, ns); x = zeros(na, ns); ap = zeros(na, ns)
    for s in 1:ns, i in 1:na, d in (0, 1)
        w = d == 1 ? P1[i, s] : 1 - P1[i, s]; w <= 0 && continue
        inc = (1 + p.subsidy) * p.α[s] * sol.e_d[d+1][i, s] * z[s] * p.Z + transfer_at(p, s) - p.lumptax
        r = p.R * a[i] + inc + net_participation(p, p.α[s], z[s]) * d
        top = floor_transfer(p, r)
        y[i, s] += w * (inc + top); x[i, s] += w * (r + top)
        ap[i, s] += w * sol.a_d[d+1][i, s]; c[i, s] += w * (r + top - sol.a_d[d+1][i, s])
    end
    nz = maximum(p.lat) ÷ nt; zi(s) = (p.lat[s] - 1) ÷ nt + 1; tt(s) = (p.lat[s] - 1) % nt + 1
    pick(f) = (I = zeros(Int, nz, nt); for s in 1:ns; f(s) && (I[zi(s), tt(s)] = s); end; all(I .> 0) || error("states missing"); I)
    E = pick(s -> st[s] === :E); U1 = pick(s -> st[s] === :U && p.dur[s] == 1); U2 = pick(s -> st[s] === :U && p.dur[s] == 2)
    # the employed's spending as one function of resources, by persistent state
    dev = 0.0
    F = map(1:nz) do k
        xs = vec(x[:, E[k, :]]); cs = vec(c[:, E[k, :]]); o = sortperm(xs)
        (x = xs[o], c = cs[o])
    end
    function ce(k, r)
        f = F[k]; r <= f.x[1] && return max(f.c[1] - (f.x[1] - r), 0.0)
        j = clamp(searchsortedlast(f.x, r), 1, length(f.x) - 1); h = f.x[j+1] - f.x[j]
        h <= 1e-14 ? f.c[j] : f.c[j] + (f.c[j+1] - f.c[j]) * min((r - f.x[j]) / h, 1.0)
    end
    li(M, s, k, w) = w * M[k, s] + (1 - w) * M[k+1, s]
    loc(v) = (k = clamp(searchsortedlast(a, v), 1, na - 1); (k, clamp((a[k+1] - v) / (a[k+1] - a[k]), 0.0, 1.0)))
    wt = [Π[E[1, 1], E[1, t]] / sum(Π[E[1, 1], E[1, :]]) for t in 1:nt]                   # the draws' weights
    Pz(S, T, k) = (r = [sum(Π[S[k, 1], T[k2, :]]) for k2 in 1:nz]; r ./ sum(r))           # persistent step, given the labour step
    cm = sum(λ .* c) / sum(λ)
    for k in 1:nz, t in 1:nt                                                              # single-valued? line t against line 1
        l = (x = x[:, E[k, 1]], c = c[:, E[k, 1]])
        for i in 1:na
            (λ[i, E[k, t]] > 1e-9 && l.x[1] <= x[i, E[k, t]] <= l.x[end]) || continue
            j = clamp(searchsortedlast(l.x, x[i, E[k, t]]), 1, na - 1); h = l.x[j+1] - l.x[j]; h > 1e-12 || continue
            dev = max(dev, abs(l.c[j] + (l.c[j+1] - l.c[j]) * (x[i, E[k, t]] - l.x[j]) / h - c[i, E[k, t]]) / cm)
        end
    end
    # quarter 1 and quarter 2, for a unit of losers with cash a[j] and persistent state k
    v = zeros(na, nz, 10)
    for k in 1:nz
        pu = Pz(U1, U2, k); pe = Pz(E, E, k)
        for j in 1:na
            for t in 1:nt
                u = U1[k, t]; e = E[k, t]
                v[j, k, 1] += wt[t] * c[j, u]; v[j, k, 2] += wt[t] * y[j, u]; v[j, k, 3] += wt[t] * c[j, e]; v[j, k, 4] += wt[t] * y[j, e]
                v[j, k, 5] += wt[t] * ce(k, x[j, u])
                ku, wu = loc(ap[j, u]); ke, we = loc(ap[j, e])
                for k2 in 1:nz, t2 in 1:nt
                    wq = wt[t] * wt[t2]
                    if pu[k2] > 0
                        s2 = U2[k2, t2]; q = wq * pu[k2]
                        v[j, k, 6] += q * li(c, s2, ku, wu); v[j, k, 7] += q * li(y, s2, ku, wu); v[j, k, 10] += q * ce(k2, li(x, s2, ku, wu))
                    end
                    if pe[k2] > 0
                        s2 = E[k2, t2]; q = wq * pe[k2]
                        v[j, k, 8] += q * li(c, s2, ke, we); v[j, k, 9] += q * li(y, s2, ke, we)
                    end
                end
            end
        end
    end
    T = zeros(na, 14)
    for s in 1:ns
        st[s] === :E || continue
        for i in 1:na
            λ[i, s] > 0 || continue
            j0, w0 = loc(ap[i, s])
            for k in 1:nz
                q = λ[i, s] * sum(Π[s, U1[k, :]]); q > 0 || continue
                for (j, w) in ((j0, w0), (j0 + 1, 1 - w0))
                    m = q * w; m > 0 || continue
                    T[j, 1] += m; T[j, 2] += m * a[j]; T[j, 3] += m * c[i, s]; T[j, 4] += m * y[i, s]
                    for n in 1:10; T[j, 4+n] += m * v[j, k, n]; end
                end
            end
        end
    end
    # the chance of still being unemployed a quarter later: one number a problem, since search is off
    stay = [sum(Π[U1[k, 1], U2[:, :]]) for k in 1:nz]; maximum(stay) - minimum(stay) < 1e-12 || error("survival differs by productivity")
    (T = T, K = agency_summary(p, sol).kolmass[1:5], dev = dev, a = collect(a), stay = stay[1])
end

c = SMOKE ? SAGEConfig(quarterly_calibrated("FR", "G"; nz = 3); na = 60, ne = 12, n_eps = 3) : quarterly_calibrated("FR", "G")
if haskey(ENV, "SAGE_V3_EXITS")          # version 3: exits by education
    include(joinpath(@__DIR__, "v3_exits.jl")); c = v3_exits(c, ENV["SAGE_V3_EXITS"])
end
if haskey(ENV, "SAGE_V3_WEALTH")         # version 3: the asset as all net wealth (v3_net_wealth.jl)
    include(joinpath(@__DIR__, "v3_wealth_config.jl")); c = v3_wealth_config(c); SMOKE && (c = SAGEConfig(c; na = 80))
end
c = floor_effort(c); cs = cells_of(c); _, bw = betas_by_cell(c)
cT = SAGEConfig(c; lumptax = c.lumptax + ui_tax_of(c))
jobs = [(g, k, p) for g in 1:2 for (k, p) in enumerate(params_of(cT, cs[g]))]
@printf("FR G, variant %s%s: %d household problems, %d asset nodes, %d draws\n", VARIANT, SMOKE ? " (smoke: values meaningless)" : "", length(jobs), c.na, c.n_eps); flush(stdout)
θ = c.theta; nt = c.n_eps; variant = VARIANT
res = pmap(jobs) do (g, k, p0)
    p = vary(update(p0; social_strength = 0.0), variant)
    channel_sums(p, solve_participation_logit(p, 1.0; theta = θ, full = true), nt)
end
all(r -> r.a == res[1].a, res) || error("the asset grids differ between household problems")
wts = [cs[g].share * bw[g][k] for (g, k, p) in jobs]
T0 = vec(sum(sum(wts[n] .* res[n].T for n in eachindex(jobs)), dims = 1))        # every loser, for the check on quarter 1
# everything reported is of those still unemployed in quarter 2, as in the study: weighted by each group's chance of it
T = sum(wts[n] .* res[n].stay .* res[n].T for n in eachindex(jobs)); K = sum(wts[n] .* res[n].K for n in eachindex(jobs))
S = vec(sum(T, dims = 1))
mine = (1 - T0[5] / T0[3], 1 - (S[10] / S[1]) / (T0[3] / T0[1])); std = (1 - K[3] / K[2], 1 - (K[5] / K[4]) / (K[2] / K[1]))
d1 = maximum(abs.(mine .- std))
@printf("CHECK falls in quarters 1 and 2: here %.8f %.8f | standard summary %.8f %.8f | largest difference %.2e\n", mine..., std..., d1)
@printf("CHECK the employed's spending as one function of resources: largest gap %.2e of mean spending\n", maximum(r.dev for r in res))
(d1 <= 1e-6 || VARIANT != "base") || error("CHECK failed")

function report(lab, S)
    @printf("%-16s cash %.2f months of income | against its own last quarter: fall %.4f %.4f\n", lab, 3 * S[2] / S[4], 1 - S[5] / S[3], 1 - S[10] / S[3])
    out = Float64[]
    for (q, o) in (("quarter 1", 4), ("quarter 2", 9), ("six months", 0))
        g(n) = o > 0 ? S[o+n] : (S[4+n] + S[9+n]) / 2
        cu, yu, ct, yt, cx = g(1), g(2), g(3), g(4), g(5); dy = yt - yu
        @printf("    %-10s income %.4f  spending %.4f of which cash %.4f news %.4f | per euro lost %.3f = cash %.3f + news %.3f\n",
                q, dy / yt, (ct - cu) / ct, (ct - cx) / ct, (cx - cu) / ct, (ct - cu) / dy, (ct - cx) / dy, (cx - cu) / dy)
        append!(out, [dy / yt, (ct - cu) / ct, (ct - cx) / ct, (cx - cu) / ct, (ct - cu) / dy, (ct - cx) / dy, (cx - cu) / dy])
    end
    println("res,FR,G,", VARIANT, ",", replace(lab, " " => "_"), ",", join([@sprintf("%.5f", v) for v in vcat(3 * S[2] / S[4], out)], ","))
end
println("\nLosers against their twins in work"); report("all", S)
for g in 1:2
    report(g == 1 ? "below tertiary" : "tertiary", vec(sum(sum(wts[n] .* res[n].stay .* res[n].T for n in eachindex(jobs) if jobs[n][1] == g), dims = 1)))
end
println("\nBy quartile of cash carried out of the job")
let cum = 0.0, Q = zeros(4, 14)
    for i in 1:size(T, 1)
        m = T[i, 1]; m > 0 || continue
        for q in 1:4
            f = max(0.0, min(cum + m, q * S[1] / 4) - max(cum, (q - 1) * S[1] / 4)) / m
            f > 0 && (Q[q, :] .+= f .* T[i, :])
        end
        cum += m
    end
    for q in 1:4; report("quartile $q", Q[q, :]); end
end
if haskey(ENV, "SAGE_V3_BAND")           # losers by cash in months of the income of all losers before the loss
    lo, hi = parse.(Float64, split(ENV["SAGE_V3_BAND"], ",")); ym = S[4] / S[1] / 3; grid = res[1].a
    println("\nBy cash carried, in months of the mean income of losers before the loss; share of losers in brackets")
    for (lab, l, h) in (("below", -Inf, lo), ("band", lo, hi), ("above", hi, Inf))
        R_ = vec(sum(T[[l <= x / ym < h for x in grid], :], dims = 1))
        R_[1] > 0 || continue
        @printf("%s %.1f to %.1f months (%.3f)\n", lab, l, h, R_[1] / S[1]); report("cash $lab", R_)
    end
    @printf("losers' cash: mean %.2f months; share at the top of the grid %.2e\n", S[2] / S[1] / ym, sum(T[end-1:end, 1]) / S[1])
end
if haskey(ENV, "SAGE_V3_WEALTH")         # is it fitted? the same economy, at the same levels of hours
    r = _solve(c, nothing; disk = false, any_thresholds = true); q = r.wealth_p50 / (4 * r.median_income); W = r.Wtot ./ r.Wtot[end]
    @printf("ECONOMY median wealth/yr %.4f (target 2.9552) | p90 %.1f of %.0f | at the top of the grid %.2e | htm %.4f | MPC 12m %.4f | fall Kolsrud %.4f | budget %.1e | %s\n",
            q, r.wealth_p90, c.a_max, 1 - W[end-2], r.hand_to_mouth_kvw, r.mpc12, r.fall_kolsrud, r.budget_gap, abs(q / 2.9552 - 1) < 0.05 ? "FITTED" : "off")
end
println("\nstudy, France: income 0.3123, spending 0.1127, per euro lost 0.335 (mean of monthly ratios 0.36), by liquidity quartile 0.56 to 0.19")
println("DONE")
