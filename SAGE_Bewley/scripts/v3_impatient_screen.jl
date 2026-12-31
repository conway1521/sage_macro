# What a group of impatient households could deliver (paper/sage_v3_two_assets.md, Section 6). A screen before any design
# is built: version 2.1's household problem, France, G, all ten types, at several levels of yearly patience, with the hours
# and taxes of the two-asset runs. So impatient a household is taken to hold cash only, which the two-asset solve has to
# confirm if the group is built. Output is read by v3_impatient_screen.py with the map (run 52743330026).
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only: it overwrites calibration_v5q_FR_G.txt in the checkout")
const LEVELS_B = [parse(Float64, x) for x in ARGS]; empty!(ARGS)
isempty(LEVELS_B) && error("give the levels of yearly patience")
open(joinpath(@__DIR__, "calibration_v5q_FR_G.txt"), "w") do io
    println(io, "# saving accounts counted as cash, run 52056140970 (runner's copy only)\nbeta_annual = 0.957000\nbeta_gap_annual = 0.100000")
end
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf
fl(v) = join([@sprintf("%.7g", x) for x in v], " ")
pr = Dict(split(l, " ")[1] => parse.(Float64, split(l, " ")[2:end]) for l in eachline(joinpath(@__DIR__, "v3_two_asset_prep.txt")))
c0 = quarterly_calibrated("FR", "G"); jobs = Any[]
for β in LEVELS_B
    c = SAGEConfig(c0; effort_by_cell = (pr["levels1"], pr["levels2"]), lumptax = c0.lumptax + pr["tax"][1], beta_bar = β^(1 / 4), beta_cell = (0.0, 0.0))
    cs = cells_of(c); _, bw = betas_by_cell(c)
    for g in 1:2, (k, p) in enumerate(params_of(c, cs[g])); push!(jobs, (β, g, k, cs[g].share * bw[g][k], update(p; social_strength = 0.0), c.theta)); end
end
out = pmap(jobs) do (β, g, k, w, p, θ)
    s = solve_participation_logit(p, 1.0; theta = θ, full = true); cel = cell_summary(p, s); a = agency_summary(p, s)
    (id = (β, g, k, w), grid = s.a, W = vec(sum(cel.W, dims = 1)), Y = cel.Y, m = [sum(a.hmass), sum(a.mpc12mass), cel.fout], K = a.kolmass[1:5])
end
println("SCREEN median ", pr["median"][1]); println("SCREEN agrid ", fl(out[1].grid)); println("SCREEN ygrid ", fl(YGRID))
for o in out
    println("SCREEN id ", join(o.id, " ")); println("SCREEN W ", fl(o.W)); println("SCREEN Y ", fl(o.Y)); println("SCREEN m ", fl(o.m)); println("SCREEN K ", fl(o.K))
end
println("DONE")
