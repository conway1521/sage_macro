# The results file behind the notebook (notebook/): the calibrated quarterly economy's choices, propensities, wealth
# distribution and responses to one-off shocks, for one country and one set of dimensions, written as JSON.
#
#   julia --project=scripts/run_env scripts/showcase_export.jl MODE CODE CFG [PAR] [PART]
#
# MODE  main    the economy itself: everything below
#       supply  mean liquid wealth at a range of real returns, by education (the asset supply curve; S off)
#       time    where an hour a week of free time goes (S on), measured by taking one hour away: given one hour more,
#               a household out of work would use less than no time, which the disutility of time does not allow
# CFG   G GS GA GSA, the dimensions switched on. PAR, the calibration whose patience (and social technology) is used:
#       PAR = CFG is the economy as fitted; PAR = GSA with another CFG switches a dimension off and holds every
#       parameter, which is what the notebook's switches show.
#
# PART  k/n solves every n-th household problem from the k-th and stores them (showcase/part_*.jls); `join` reads the
#       stored parts and writes the JSON. With S on, one economy is several hundred problems and outgrows one runner.
#
# Choices by wealth are policy functions averaged over the income states of a group (education by labour status) at
# each state's stationary mass, the same weights at every level of wealth, so a curve moves with wealth only.
# One-off shocks change the distribution of households at date 0 and nothing else: prices, taxes, the chances of losing
# and finding work and (with S) the community's participation rate that each household takes as given stay at their
# steady state. The choices are then the steady state's own, and only the distribution is moved forward.
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf, Serialization
@everywhere using SparseArrays

mode, code, cfg = ARGS[1], uppercase(ARGS[2]), uppercase(ARGS[3])
par = length(ARGS) >= 4 ? uppercase(ARGS[4]) : cfg
const PART = length(ARGS) >= 5 ? ARGS[5] : ""
const PARTS_DIR = joinpath(@__DIR__, "showcase"); part_stem() = "part_$(mode)_$(code)_$(cfg)_at_$(par)_"
"""
    in_parts(f, jobs, mapper)

`mapper(f, jobs)`, or with PART = k/n only its share, stored, after which the script ends; with PART = join the stored shares.
"""
function in_parts(f, jobs, mapper)
    PART == "" && return mapper(f, jobs)
    if PART == "join"
        fs = filter(x -> startswith(x, part_stem()) && endswith(x, ".jls"), readdir(PARTS_DIR)); out = Vector{Any}(undef, length(jobs)); seen = falses(length(jobs))
        for x in fs, (i, v) in deserialize(joinpath(PARTS_DIR, x)); out[i] = v; seen[i] = true; end
        all(seen) || error("$(count(.!seen)) of $(length(jobs)) problems are missing from the $(length(fs)) stored parts")
        return out
    end
    k, n = parse.(Int, split(PART, "/")); idx = collect(k:n:length(jobs)); res = mapper(f, jobs[idx])
    mkpath(PARTS_DIR); serialize(joinpath(PARTS_DIR, part_stem() * "$(k).jls"), collect(zip(idx, res)))
    println("part $k of $n: $(length(idx)) of $(length(jobs)) jobs stored\nDONE"); exit(0)
end
const HQ = 20                                        # quarters followed after a shock or a windfall
readkv(f) = (d = Dict{String,String}(); for l in eachline(f); t = strip(l); (isempty(t) || startswith(t, "#") || !occursin("=", t)) && continue;
                 k, v = strip.(split(t, "=", limit = 2)); d[k] = v; end; d)

"The configuration `cfg` at the patience, and with S the social technology, of the calibration `par`."
function config_at(code, cfg, par)
    c = quarterly_calibrated(code, cfg)
    par == cfg && return c
    q = readkv(joinpath(@__DIR__, "calibration_v5q_$(code)_$(par).txt"))
    β = parse(Float64, q["beta_annual"]); gap = parse(Float64, q["beta_gap_annual"])
    c = SAGEConfig(c; beta_bar = β^(1 / 4), beta_cell = ((β - gap)^(1 / 4) - β^(1 / 4), 0.0))
    (c.S && haskey(q, "kappa")) ? SAGEConfig(c; kappa = parse(Float64, q["kappa"]), sigma_m = parse(Float64, q["sigma_m"])) : c
end

# ------------------------------------------------------------------ one household problem
@everywhere function showcase_summary(p, sol, xa, lump, H)
    a = sol.a; λ = sol.lambda; P1 = sol.P1; na = length(a)
    z, Π = SAGEBewley.income_process(p); ns = length(z); stv = stypes(p)
    grp = [stv[s] === :E ? 1 : stv[s] === :N ? 3 : 2 for s in 1:ns]        # in work; out of work and looking; inactive
    ex(f, q) = interp_ext(a, f, q)
    # expected consumption, income, next assets, over the participation choice (as agency_summary)
    cb = zeros(na, ns); yb = zeros(na, ns); sb = zeros(na, ns); ch = zeros(na, ns)
    for s in 1:ns, i in 1:na, d in (0, 1)
        w = d == 1 ? P1[i, s] : 1 - P1[i, s]; w <= 0 && continue
        lab = (1 + p.subsidy) * p.α[s] * sol.e_d[d+1][i, s] * z[s] * p.Z; tr = transfer_at(p, s)
        x = p.R * a[i] + lab - p.lumptax + net_participation(p, p.α[s], z[s]) * d + tr
        ap = sol.a_d[d+1][i, s]
        cb[i, s] += w * (x + floor_transfer(p, x) - ap) / p.pc; yb[i, s] += w * (lab + tr); sb[i, s] += w * ap
    end
    # the transition over a quarter with the search chosen: T[from, to]
    srch = !isempty(p.search_k); Pf = copy(Π); Ps = copy(Π); lam(s) = isempty(p.search_lam) ? 1.0 : p.search_lam[s]
    if srch
        emp = isemp(p)
        for s in 1:ns
            p.search_k[s] > 0 || continue
            r = Π[s, :] .* emp; f = sum(r); Pf[s, :] = r ./ f; Ps[s, :] = (Π[s, :] .- r) ./ (1 - f)
        end
    end
    I_ = Int[]; J_ = Int[]; V_ = Float64[]; id(i, s) = (s - 1) * na + i
    for s in 1:ns, i in 1:na
        on = srch && p.search_k[s] > 0
        for d in (0, 1)
            w = d == 1 ? P1[i, s] : 1 - P1[i, s]; w <= 0 && continue
            ap = sol.a_d[d+1][i, s]; k = clamp(searchsortedlast(a, ap), 1, na - 1); wk = clamp((a[k+1] - ap) / (a[k+1] - a[k]), 0.0, 1.0)
            pw = on ? SAGEBewley.interp_lin(a, view(sol.search_xs, :, s), ap) * lam(s) : 0.0
            on && (ch[i, s] += w * pw)
            for s2 in 1:ns
                pr = on ? pw * Pf[s, s2] + (1 - pw) * Ps[s, s2] : Π[s, s2]; pr > 0 || continue
                push!(I_, id(i, s)); push!(J_, id(k, s2)); push!(V_, w * pr * wk)
                push!(I_, id(i, s)); push!(J_, id(k + 1, s2)); push!(V_, w * pr * (1 - wk))
            end
        end
        on || (grp[s] == 2 && (ch[i, s] = sum(Π[s, s2] for s2 in 1:ns if stv[s2] === :E)))
    end
    T = sparse(I_, J_, V_, na * ns, na * ns); Tt = sparse(transpose(T))
    # propensities out of one month of the household's own income
    Cs = Matrix{Float64}[cb]; for t in 1:H-1; push!(Cs, reshape(T * vec(Cs[end]), na, ns)); end
    C12 = sum(Cs[1:p.ppy])
    mq = zeros(na, ns); sq = zeros(na, ns); m12 = zeros(na, ns); pq = zeros(na, ns); imp = zeros(H)
    for s in 1:ns, i in 1:na
        Δ = yb[i, s] * p.ppy / 12; Δ > 0 || continue; q = a[i] + Δ / p.R
        mq[i, s] = p.pc * (ex(view(cb, :, s), q) - cb[i, s]) / Δ; sq[i, s] = (ex(view(sb, :, s), q) - sb[i, s]) / Δ
        m12[i, s] = p.pc * (ex(view(C12, :, s), q) - C12[i, s]) / Δ
        pq[i, s] = SAGEBewley.interp_lin(a, view(P1, :, s), min(q, a[end])) - P1[i, s]       # change in the chance of taking part
        λ[i, s] > 0 && for t in 1:H; imp[t] += λ[i, s] * p.pc * (ex(view(Cs[t], :, s), q) - Cs[t][i, s]) / Δ; end
    end
    # curves on the common wealth grid: sums over states at the states' mass (divide by `gm`)
    ω = vec(sum(λ, dims = 1)); gm = [sum(ω[grp .== g]) for g in 1:3]
    cur(F) = [sum(ω[s] * SAGEBewley.interp_lin(a, view(F, :, s), x) for s in 1:ns if grp[s] == g; init = 0.0) for x in xa, g in 1:3]
    net = sb .- a
    dens = hcat([vec(sum(λ[:, grp .== g], dims = 2)) for g in 1:3]...)
    # one-off shocks: the distribution at date 0, then forward with the steady state's choices
    htm = [a[i] <= yb[i, s] * p.ppy / 52 ? 1.0 : 0.0 for i in 1:na, s in 1:ns]
    raise(who) = begin
        L = zeros(na, ns)
        for s in 1:ns, i in 1:na
            m = λ[i, s]; m > 0 || continue
            if !who(s); L[i, s] += m; continue; end
            q = min(a[i] + lump / p.R, a[end]); k = clamp(searchsortedlast(a, q), 1, na - 1); wk = (a[k+1] - q) / (a[k+1] - a[k])
            L[k, s] += m * wk; L[k+1, s] += m * (1 - wk)
        end
        L
    end
    pU = partner_index(p, :U); lose = copy(λ)
    for s in 1:ns; stv[s] === :E || continue; lose[:, pU[s]] .+= 0.01 .* λ[:, s]; lose[:, s] .-= 0.01 .* λ[:, s]; end
    function path(L0)
        out = zeros(H + 1, 8); v = vec(copy(L0))
        for t in 1:H+1
            L = reshape(v, na, ns)
            out[t, 1] = sum(L .* cb); for g in 1:3; out[t, 1+g] = sum(L[:, grp .== g]); end
            out[t, 5] = sum(L .* a); out[t, 6] = sum(L .* htm)
            out[t, 7] = sum(L[:, grp .== 1] .* P1[:, grp .== 1]); out[t, 8] = sum(L[:, grp .== 2] .* ch[:, grp .== 2])
            v = Tt * v
        end
        out
    end
    (gm = gm, c = cur(cb), save = cur(net), mpc_q = cur(mq), mps_q = cur(sq), mpc12 = cur(m12), take = cur(P1), take_w = cur(pq), find = cur(ch),
     dens = dens, m12a = vec(sum(λ .* m12, dims = 2)), impc = imp, income = sum(λ .* yb),
     base = path(λ), cash = path(raise(s -> true)), cashu = path(raise(s -> grp[s] == 2)), jobs = path(lose))
end
mix(ds, w) = (; (k => sum(w[i] .* getfield(ds[i], k) for i in eachindex(ds)) for k in keys(ds[1]))...)

# ------------------------------------------------------------------ JSON, by hand (no package needed)
js(x::Bool) = string(x); js(x::Integer) = string(x); js(x::AbstractString) = "\"" * x * "\""
js(x::Real) = isfinite(x) ? string(round(Float64(x), sigdigits = 6)) : "null"
js(x::Tuple) = js(collect(x)); js(x::AbstractVector) = "[" * join(js.(x), ",") * "]"
js(x::AbstractMatrix) = "[" * join([js(x[:, j]) for j in 1:size(x, 2)], ",") * "]"     # a list of columns
js(x::NamedTuple) = "{" * join(["\"$k\":" * js(v) for (k, v) in pairs(x)], ",") * "}"
js(x::Pair) = js(x[1]) * ":" * js(x[2])
save_json(x, name) = (d = joinpath(@__DIR__, "showcase"); mkpath(d); f = joinpath(d, name); write(f, js(x)); println("wrote ", f, " (", filesize(f), " bytes)"))

# the hours each job asks are found once, at the calibrated economy, and held in every exercise below (a higher return or
# an extra hour of free time does not rewrite the job; households who choose their hours, with A, do respond)
const TEST = get(ENV, "SHOWCASE_TEST", "0") == "1"                  # a coarse grid, to test the script and nothing else
coarse(c) = !TEST ? c : c.S ? SAGEConfig(c; na = 60, ugrid = [0.0, 2.0, 5.0, 10.0, 18.0, 30.0]) : SAGEConfig(c; na = 60)
c0 = floor_effort(coarse(config_at(code, cfg, par))); cs = cells_of(c0)
@printf("%s %s at the parameters of %s: mode %s\n", code, cfg, par, mode); flush(stdout)

if mode == "main"
    # the lump sum is one month of mean income in the country's G economy, the same in every configuration
    # (read from its results file where that is there, `notebook/results`, solved otherwise)
    gf = joinpath(@__DIR__, "..", "..", "notebook", "results", "$(code)_G_at_G.json")
    ymean = isfile(gf) ? parse(Float64, match(r"\"mean_income\":([0-9.eE+-]+)", read(gf, String))[1]) :
            _solve(coarse(quarterly_calibrated(code, "G")), nothing; disk = false, any_thresholds = true).mean_income
    lump = ymean * 4 / 12; ybase = 4 * ymean
    xa = ybase .* 2.0 .* (range(0, 1, length = 60) .^ 2)                  # nought to two years of mean income
    c = c0; cT = SAGEConfig(c; lumptax = c.lumptax + ui_tax_of(c)); _, bw = betas_by_cell(c)
    ug = c.S ? c.ugrid : [0.0]
    jobs = [(g, i, run) for g in 1:2 for i in eachindex(bw[g]) for run in Iterators.partition(eachindex(ug), 6)]
    ps = [params_of(cT, cs[g]) for g in 1:2]; θ = c.theta
    res = in_parts(jobs, pmap) do (g, i, run)
        V = nothing
        map(run) do j
            p = update(ps[g][i]; social_strength = ug[j])
            s = solve_participation_logit(p, 1.0; theta = θ, full = true, V0 = V); V = s
            o = (g, i, j, merge(cell_summary(p, s; thresholds = nothing), agency_summary(p, s)), showcase_summary(p, s, xa, lump, HQ), s.a)
            GC.gc(); o                                              # each worker sees only its own heap, and three share the runner
        end
    end
    tab = Dict((r[1], r[2], r[3]) => r for b in res for r in b); agrid = tab[(1, 1, 1)][6]
    fam(k) = [[k == 4 ? collapse_all([tab[(g, i, j)][4] for i in eachindex(bw[g])], bw[g]) : mix([tab[(g, i, j)][5] for i in eachindex(bw[g])], bw[g])
               for j in eachindex(ug)] for g in 1:2]
    r = c.S ? _solve(c0, nothing; fams = fam(4), disk = false, any_thresholds = true) : _solve(c0, nothing; disk = false, any_thresholds = true)
    sf = fam(5)
    if c.S          # taking part out of work follows the measured ratio, as impose_unemployed_ratio, node by node
        full(M) = (rE = M[:, 7] ./ M[:, 2]; hcat(M, M[:, 7] .+ min.(c.unemployed_ratio .* rE, 1.0) .* (M[:, 3] .+ M[:, 4])))
        sf = [[merge(n, (base = full(n.base), cash = full(n.cash), cashu = full(n.cashu), jobs = full(n.jobs))) for n in f] for f in sf]
    end
    arg = c.omega + (1 - c.omega) * r.rate
    P = [c.S ? mix(sf[g], node_weights(c, cs[g].B, arg)) : sf[g][1] for g in 1:2]
    sh = [cs[g].share for g in 1:2]; pop = mix(P, sh)
    # the distribution of liquid wealth, in years of mean income
    d = vec(sum(pop.dens, dims = 2)); F = cumsum(d); q = agrid ./ ybase
    pct = [q[min(searchsortedfirst(F, x - 1e-12), length(q))] for x in 0.01:0.01:0.99]
    Lz = cumsum(d .* agrid); lor = [SAGEBewley.interp_lin([0.0; F], [0.0; Lz ./ Lz[end]], x) for x in 0:0.01:1]
    F0 = [0.0; F[1:end-1]]; qm = zeros(5); qn = zeros(5)
    for i in eachindex(d), k in 1:5
        w = d[i] > 0 ? max(0.0, min(F[i], k / 5) - max(F0[i], (k - 1) / 5)) / d[i] : 0.0
        qm[k] += w * pop.m12a[i]; qn[k] += w * d[i]
    end
    # median liquid wealth over the group's own median annual income, the HFCS's ratio of medians, by education
    rmed(g) = cdf_quantile(agrid, vec(sum(r.pooled[g].W, dims = 1)), 0.5) / (4 * cdf_quantile(YGRID, r.pooled[g].Y, 0.5))
    pack(X) = (weight = X.gm, c = X.c ./ X.gm' ./ ymean, save = X.save ./ X.gm' ./ ymean, mpc_q = X.mpc_q ./ X.gm', mps_q = X.mps_q ./ X.gm',
               mpc12 = X.mpc12 ./ X.gm', take_part = X.take ./ X.gm', take_part_windfall = X.take_w ./ X.gm', find_work = X.find ./ X.gm')
    hist(X) = (e = ybase .* [0; 0.01; 0.02; 0.04; 1/12; 0.125; 0.25; 0.5; 0.75; 1; 1.5; 2; 1e9]; dd = vec(sum(X.dens, dims = 2)) ./ sum(X.dens);
               (edges = e[1:end-1] ./ ybase, share = [sum(dd[(agrid .>= e[k]) .& (agrid .< e[k+1])]) for k in 1:length(e)-1]))
    cols = ["consumption", "in_work", "looking", "inactive", "wealth", "hand_to_mouth", "taking_part_in_work", "job_finding", "taking_part"]
    chk = maximum(abs.(pop.base[end, :] .- pop.base[1, :]) ./ max.(abs.(pop.base[1, :]), 1e-9))
    @printf("  steady state held forward %d quarters: largest relative change %.2e\n", HQ, chk)
    @printf("  consumption %.5f against %.5f; twelve-month MPC %.4f against %.4f; rate %.4f\n", pop.base[1, 1], r.consumption, sum(pop.m12a), r.mpc12, r.rate)
    chk < 1e-3 || error("the steady state does not stand still")
    abs(sum(pop.m12a) - r.mpc12) < 1e-4 || error("the twelve-month MPC does not reproduce the model's own")
    save_json((country = code, config = cfg, parameters = par, lump = lump / ymean, mean_income = ymean,
               wealth = xa ./ ybase, low = pack(P[1]), high = pack(P[2]), share_low = sh[1],
               moments = (hand_to_mouth = r.hand_to_mouth_kvw, hand_to_mouth_low = r.hand_to_mouth_cell[1], hand_to_mouth_high = r.hand_to_mouth_cell[2],
                          mpc12 = r.mpc12, mpc_quarter = r.mpc, mps_quarter = r.mps, taking_part = r.rate, taking_part_low = r.pooled[1].rate, taking_part_high = r.pooled[2].rate, multiplier = 1 / (1 - r.slope), median_wealth = r.wealth_p50 / ybase,
                          mean_wealth = sum(d .* agrid) / ybase, fall_on_job_loss = r.fall_kolsrud, out_of_work = r.unemployment, months_out_36 = r.nonemp.months36,
                          median_income = r.median_model / ymean, median_ratio = r.wealth_p50 / (4 * r.median_model), median_ratio_low = rmed(1), median_ratio_high = rmed(2), consumption = r.consumption / ymean,
                          dread_cost = r.dread_cost_E, search_cost = r.search_cost_out, propensity_take_part = r.mpp),
               mpc_quintile = qm ./ qn, windfall = pop.impc, percentiles = pct, lorenz = lor, hist_all = hist(pop), hist_low = hist(P[1]), hist_high = hist(P[2]),
               path_columns = cols[1:size(pop.base, 2)], base = pop.base, cash_all = pop.cash, cash_unemployed = pop.cashu, job_losses = pop.jobs),
              "$(code)_$(cfg)_at_$(par).json")
elseif mode == "supply"
    c0.S && error("the asset supply curve is run with S off")
    rows = in_parts([c0.R_one^4 - 1; -0.02:0.01:0.05], map) do ra
        r = _solve(SAGEConfig(c0; R_one = (1 + ra)^(1 / 4)), nothing; disk = false, any_thresholds = true)
        W(g) = (F = vec(sum(r.pooled[g].W, dims = 1)); diff([0.0; F]))      # W is cumulative over assets
        A = [sum(W(g) .* r.agrid) / sum(W(g)) for g in 1:2]; tot = sum(cs[g].share * A[g] for g in 1:2)
        top = sum(cs[g].share * W(g)[end] for g in 1:2)
        @printf("  real return %+.4f: mean liquid wealth %.4f (low %.4f, high %.4f), hand-to-mouth %.4f, at the grid's top %.1e\n", ra, tot, A..., r.hand_to_mouth_kvw, top); flush(stdout)
        [ra, tot / (4 * r.mean_income), A[1] / (4 * r.mean_income), A[2] / (4 * r.mean_income), r.hand_to_mouth_kvw, top]
    end
    save_json((country = code, config = cfg, parameters = par, columns = ["real_return", "all", "low", "high", "hand_to_mouth", "mass_at_top"], rows = rows), "$(code)_$(cfg)_at_$(par)_supply.json")
elseif mode == "time"
    c0.S || error("the time experiment needs S")
    h = -0.01                                                             # one per cent of the time endowment, about an hour a week, less
    vs = [c0, SAGEConfig(c0; time_bonus = h)]; bw = betas_by_cell(c0)[2]; θ = c0.theta; ug = c0.ugrid
    ps = [[params_of(SAGEConfig(c; lumptax = c.lumptax + ui_tax_of(c)), cs[g]) for g in 1:2] for c in vs]
    jobs = [(v, g, i, run) for v in 1:2 for g in 1:2 for i in eachindex(bw[g]) for run in Iterators.partition(eachindex(ug), 6)]
    res = in_parts(jobs, pmap) do (v, g, i, run)
        V = nothing
        map(run) do j
            p = update(ps[v][g][i]; social_strength = ug[j])
            s = solve_participation_logit(p, 1.0; theta = θ, full = true, V0 = V); V = s
            o = ((v, g, i, j), merge(cell_summary(p, s; thresholds = nothing), agency_summary(p, s))); GC.gc(); o
        end
    end
    tab = Dict(r[1] => r[2] for b in res for r in b)
    sol(v) = _solve(vs[v], nothing; fams = [[collapse_all([tab[(v, g, i, j)] for i in eachindex(bw[g])], bw[g]) for j in eachindex(ug)] for g in 1:2],
                    disk = false, any_thresholds = true)
    r0 = sol(1); r1 = sol(2)
    κ = 1 + sum(cs[g].share * cs[g].τ for g in 1:2)
    work = κ * (r1.mean_effort_employed - r0.mean_effort_employed) / h; part = c0.qbar * (r1.rate_E - r0.rate_E) / h
    @printf("  of an hour of free time: work %.4f, taking part %.4f, leisure %.4f\n", work, part, 1 - work - part)
    save_json((country = code, config = cfg, parameters = par, work = work, taking_part = part, leisure = 1 - work - part, rate_change = (r1.rate - r0.rate) / h, rate = r0.rate, h = h), "$(code)_$(cfg)_at_$(par)_time.json")
else
    error("mode is main, supply or time")
end
println("DONE")
