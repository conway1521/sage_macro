# Version 3: exits from unemployment by education (data/labour/exits_by_education.csv), laid over version 2.1's quarterly
# economy without changing it. Included after modular_workers.jl. `v3_exits(c, set)` takes a configuration of
# duration_config, gives each group its own exits, sets job loss and the flow from work to inactivity again to the group's
# unemployment rate and inactive share, and refits the income process on each group's chain, as duration_config does.
# The exits reach the solver and the tax through chain_flows, whose keywords come last in every call of labour_chain and so
# replace the national ones.
@everywhere const V3_FLOWS = Ref{Any}(nothing)
@everywhere function chain_flows(c, gi::Int)
    base = (sU = isempty(c.sU_vec) ? zeros(c.nU) : c.sU_vec, sL = c.sL, ιE = c.iotaE[gi], νE = c.nuE, νU = c.nuU, withN = c.withN, entN = c.entN)
    V3_FLOWS[] === nothing ? base : merge(base, V3_FLOWS[][gi])
end

function v3_exits(c, set::AbstractString)
    c.country == "FR" || error("the exits by education are France's")
    rows = [split(l, ",") for l in eachline(joinpath(@__DIR__, "..", "..", "data", "labour", "exits_by_education.csv")) if startswith(l, set * ",")]
    length(rows) == 2 || error("no set $set")
    v = [parse.(Float64, r[3:end]) for r in rows]
    five(x) = [x[1], x[2], x[3], x[3], x[4], x[4], x[4], x[4]]
    fl = ntuple(2) do g
        w = v[g][1:5]; q = v[g][6]; n = w .* (q / (1 - q))
        (hU = five(w), sU = five(n), sL = n[5])
    end
    hL = (v[1][5], v[2][5]); νE, νU = v[1][7], v[1][8]
    chain(g, δ, ι; nz = 2) = labour_chain(SAGEParams(nz = nz, α = fill(1.0, nz), B = fill(1.0, nz)); nU = c.nU, hL = hL[g], δ = δ, ιE = ι, νE = νE, νU = νU, withN = true, fl[g]...)
    function bis(f, lo, hi)
        for _ in 1:80; m = (lo + hi) / 2; f(m) < 0 ? (lo = m) : (hi = m); end
        (lo + hi) / 2
    end
    fit = ntuple(2) do g
        u, N = v[g][9], v[g][10]
        δfor(ι) = bis(δ -> (ch = chain(g, δ, ι); m = sum(ch.mass[ch.iU]) + ch.mass[ch.iL]; m / (m + ch.mass[ch.iE]) - u), 1e-7, 0.3)
        ι = bis(ι -> chain(g, δfor(ι), ι).mass[c.nU + 3] - N, 0.0, 0.2)
        δ = δfor(ι)
        @printf("group %d: job loss %.5f, work to inactivity %.5f | from the data script %.5f %.5f\n", g, δ, ι, v[g][11], v[g][12])
        max(abs(δ - v[g][11]), abs(ι - v[g][12])) < 1e-5 || error("job loss or the flow into inactivity differs from the data script's")
        (δ = δ, ι = ι)
    end
    pub(k) = manual_input(c.country, k)
    inc = ntuple(2) do g
        lo = g == 1 ? "low" : "high"
        r = quarterly_income(c.nz, c.n_eps, pub("rho_$lo"), sqrt(pub("var_persistent_$lo")), sqrt(pub("var_transitory_$lo"));
                             nU = c.nU, hU = fl[g].hU, hL = hL[g], δ = fit[g].δ, rrU = c.rrU_vec, rrL = c.rr_long,
                             flows = (sU = fl[g].sU, sL = fl[g].sL, ιE = fit[g].ι, νE = νE, νU = νU, withN = true, entN = false), stay = c.eps_stay, fix_rho = true)
        @printf("group %d income: sds %.4f / %.4f, annual autocovariances %s against %s\n", g, r.sηq, r.sεq, string(round.(r.fit[1:3], digits = 4)), string(round.(r.target[1:3], digits = 4)))
        r
    end
    for w in procs(); remotecall_fetch(x -> (V3_FLOWS[] = x; nothing), w, fl); end
    SAGEConfig(c; f_long = hL, nuE = νE, nuU = νU, delta = (fit[1].δ, fit[2].δ), iotaE = (fit[1].ι, fit[2].ι),
               rho_cell = (inc[1].ρq, inc[2].ρq), eta_cell = (inc[1].sηq, inc[2].sηq), sd_eps_cell = (inc[1].sεq, inc[2].sεq))
end
