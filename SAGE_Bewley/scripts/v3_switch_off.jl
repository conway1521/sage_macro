# Version 3 with the second asset switched off against version 2.1, France, G, all ten household types (test_egm2_floor.jl
# does one). A cost nobody can pay and no wealth in the second asset: every summary must agree to six decimals
# (paper/sage_v3_two_assets.md, stage 2). Runs on GitHub: probe.yml, script v3_switch_off.jl.
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only")
include(joinpath(@__DIR__, "modular_workers.jl"))
include(joinpath(@__DIR__, "v3_levels_parallel.jl"))
using Printf
c = Base.invokelatest(floor_effort, quarterly_calibrated("FR", "G")); cs = cells_of(c); cT = SAGEConfig(c; lumptax = c.lumptax + ui_tax_of(c))
jobs = [(g, k, update(p; social_strength = 0.0)) for g in 1:2 for (k, p) in enumerate(params_of(cT, cs[g]))]; θ = c.theta
out = pmap(jobs) do (g, k, p)
    s1 = solve_participation_logit(p, 1.0; theta = θ, full = true)
    p2 = update(p; illiquid = true, chi0 = 1e6, nk = 2, k_max = 1.0, k_mid = 0.0, k_sub = 1, Rk = 1.0, death = 0.0, solver = :egm)
    s2 = solve_two_asset_egm(p2, 1.0; theta = θ, full = true, howard = 10)
    g1 = agency_summary(p, s1); g2 = agency_summary(p2, s2); d = Dict{String,Float64}()
    d["distribution"] = maximum(abs.(s1.lambda .- dropdims(sum(s2.lambda; dims = 2); dims = 2)))
    for f in (:hmass, :whmass, :rmass, :cmass, :mpcmass, :mpc12mass, :pmass, :pinc, :dmass, :nonempmass, :lumpmass)
        d[String(f)] = abs(sum(getfield(g1, f)) - sum(getfield(g2, f)))
    end
    d["job loss sums"] = maximum(abs.(g1.kolmass[1:5] .- g2.kolmass[1:5]))
    d["value (relative)"] = abs(sum(g1.vmass) / sum(g2.vmass) - 1)
    (g, k, d)
end
bad = 0
for (g, k, d) in out
    w = argmax(d); d[w] <= 1e-6 || (global bad += 1)
    @printf("cell %d type %d: largest difference %.1e in %s %s\n", g, k, d[w], w, d[w] <= 1e-6 ? "ok" : "FAILS")
end
println(bad == 0 && length(out) == 10 ? "ALL TEN AGREE" : "FAILED for $bad of $(length(out))")
