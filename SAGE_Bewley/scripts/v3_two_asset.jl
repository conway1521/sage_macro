# Version 3, two assets (paper/sage_v3_two_assets.md): version 2.1's quarterly France, G, with a second asset that earns
# more and costs a fixed amount to move (Kaplan and Violante 2014). Version 2.1's files are read and not changed.
#
#   v3_two_asset.jl prep                              hours, taxes and median income of version 2.1, to v3_two_asset_prep.txt
#   v3_two_asset.jl solve CELL TYPE BETA CHI0 [GAP TOP NODES DTAX RCASH DEATH LOSS]   one education cell and permanent type, to v3_two_asset_out.txt
#
# BETA is yearly patience, the same in both cells unless GAP is given (GAP is taken off below tertiary). CHI0 is the cost
# of moving in quarters of version 2.1's median disposable income. DEATH is the yearly chance of leaving, replaced by a household
# with no wealth; BETA then includes survival, and the wealth left behind leaves the model. LOSS multiplies the chance of losing
# a job. Without them (0 and 1) the model is the one of Sections 3 to 14 of the note. Cash earns version 2.1's return and the second asset
# the measured premium of housing over bills on top, as in the wealth test. The hours a job asks and the tax are version
# 2.1's, so that nothing but the way wealth is held differs; the reduce step reports by how much the floor's outlay moves.
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only: it overwrites calibration_v5q_FR_G.txt in the checkout")
const TA_ARGS = copy(ARGS); empty!(ARGS)
length(TA_ARGS) >= 1 && TA_ARGS[1] in ("prep", "solve") || error("usage: prep | solve CELL TYPE BETA CHI0 [GAP]")
open(joinpath(@__DIR__, "calibration_v5q_FR_G.txt"), "w") do io
    println(io, "# saving accounts counted as cash, run 52056140970 (runner's copy only)\nbeta_annual = 0.957000\nbeta_gap_annual = 0.100000")
end
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf
const PREP = joinpath(@__DIR__, "v3_two_asset_prep.txt"); const OUT = joinpath(@__DIR__, "v3_two_asset_out.txt")
fl(v) = join([@sprintf("%.12g", x) for x in v], " ")
c0 = quarterly_calibrated("FR", "G")

if TA_ARGS[1] == "prep"
    include(joinpath(@__DIR__, "v3_levels_parallel.jl"))
    c = Base.invokelatest(floor_effort, c0); T = ui_tax_of(c); r = _solve(c, nothing; disk = false, any_thresholds = true)
    @printf("version 2.1, saving accounts as cash: median wealth/yr %.4f, htm %.4f, MPC 12m %.4f, fall Kolsrud %.4f, tax %.6f, floor outlay %.6f\n",
            r.wealth_p50 / (4 * r.median_income), r.hand_to_mouth_kvw, r.mpc12, r.fall_kolsrud, T, r.floor_outlay)
    open(PREP, "w") do io
        println(io, "levels1 ", fl(c.effort_by_cell[1])); println(io, "levels2 ", fl(c.effort_by_cell[2]))
        println(io, "tax ", fl(T)); println(io, "outlay ", fl(r.floor_outlay)); println(io, "median ", fl(r.median_income))
    end
    println("DONE"); exit(0)
end

ci, t = parse.(Int, TA_ARGS[2:3]); β, χ = parse.(Float64, TA_ARGS[4:5]); gap = length(TA_ARGS) >= 6 ? parse(Float64, TA_ARGS[6]) : 0.0
top = length(TA_ARGS) >= 7 ? parse(Float64, TA_ARGS[7]) : 160.0; nodes = length(TA_ARGS) >= 8 ? round(Int, parse(Float64, TA_ARGS[8])) : 36     # the wealth grid
dtax = length(TA_ARGS) >= 9 ? parse(Float64, TA_ARGS[9]) : 0.0     # change in the tax, to close the floor's cost at a fit
rcash = length(TA_ARGS) >= 10 ? parse(Float64, TA_ARGS[10]) : manual_input("FR", "r_deposits_real")     # yearly return on cash, version 2.1's unless given (Section 13)
death = length(TA_ARGS) >= 11 ? parse(Float64, TA_ARGS[11]) : 0.0; loss = length(TA_ARGS) >= 12 ? parse(Float64, TA_ARGS[12]) : 1.0     # Section 15
sv = (1 - death)^(1 / 4)
0 <= death < 1 && loss > 0 || error("DEATH in [0, 1), LOSS above 0")
0 < β < 1 && χ >= 0 && gap >= 0 || error("patience in (0, 1), cost and gap not negative")
pr = Dict(split(l, " ")[1] => parse.(Float64, split(l, " ")[2:end]) for l in eachline(PREP))
med = pr["median"][1]
R2 = manual_input("FR", "r_deposits_real") + manual_input("FR", "illiquid_premium")
c = SAGEConfig(c0; effort_by_cell = (pr["levels1"], pr["levels2"]), lumptax = c0.lumptax + pr["tax"][1] + dtax, beta_bar = β^(1 / 4) / sv,
               beta_cell = (((β - gap)^(1 / 4) - β^(1 / 4)) / sv, 0.0), R_one = rcash^(1 / 4), illiquid = true, chi0 = χ * med, death = death,
               nb = 120, b_max = c0.a_max, nk = nodes, k_max = top, k_mid = 32 * med, k_sub = 4)
cs = cells_of(c); _, bw = betas_by_cell(c); w = cs[ci].share * bw[ci][t]
p = update(params_of(c, cs[ci])[t]; social_strength = 0.0, Rk = R2^(1 / 4))
st = stypes(p); EM = findall(st .== :E); UN = findall(st .== :U)
if loss != 1
    Π2 = copy(p.Π_override)
    for s in EM
        q = sum(Π2[s, UN]); q > 0 && loss * q < 1 || error("job loss out of range")
        for s2 in eachindex(st); Π2[s, s2] *= st[s2] === :U ? loss : (1 - loss * q) / (1 - q); end
    end
    global p = update(p; Π_override = Π2)
end
@printf("leaving %.4f a year, job loss x %.2f: %.5f a quarter\n", death, loss, sum(p.Π_override[EM[1], UN]))
@printf("cell %d type %d weight %.4f | patience %.4f, cost %.3f quarters of income | R %.5f Rk %.5f a quarter | %d states, cash %d x wealth %d, %d threads\n",
        ci, t, w, β - (ci == 1 ? gap : 0.0), χ, p.R, p.Rk, p.nz, p.na, p.nk, Threads.nthreads()); flush(stdout)
tt = @elapsed s = solve_participation_logit(p, 1.0; theta = c.theta, full = true)
s0a = s.a; s0k = s.k; cel = cell_summary(p, s); g = agency_summary(p, s); λ = s.lambda
@printf("solved in %.1f min, %d full steps, stalled %.1e\n", tt / 60, s.iters, s.stalled); flush(stdout)
# net wealth on a grid that reaches both tops
NG = SAGEBewley.exponential_grid(0.0, top + 40.0, 800, 3.0); N = zeros(length(NG))
for m in eachindex(s.k), i in eachindex(s.a)
    q = sum(view(λ, i, m, :)); q > 0 || continue
    x = s.a[i] + s.k[m]; j = clamp(searchsortedlast(NG, x), 1, length(NG) - 1); u = clamp((x - NG[j]) / (NG[j+1] - NG[j]), 0.0, 1.0)
    N[j] += q * (1 - u); N[j+1] += q * u
end
open(OUT, "w") do io
    println(io, "id ", ci, " ", t, " ", β, " ", χ, " ", gap, " ", top); println(io, "w ", w); println(io, "stalled ", s.stalled); println(io, "rcash ", rcash)
    println(io, "median ", med); println(io, "outlay21 ", pr["outlay"][1])
    println(io, "agrid ", fl(s.a)); println(io, "W ", fl(vec(sum(cel.W, dims = 1)))); println(io, "ngrid ", fl(NG)); println(io, "N ", fl(cumsum(N)))
    println(io, "ygrid ", fl(YGRID)); println(io, "Y ", fl(cel.Y))
    println(io, "mom ", fl([sum(g.hmass), sum(g.whmass), sum(g.mpc12mass), sum(λ .* s.Padj), cel.fout, sum(λ[:, end-1:end, :]), sum(λ[end-1:end, :, :]), sum(λ[:, 1, :])]))
    # those in work and those about to lose the job: mass, cash and net wealth held (Section 15)
    qU = [s in EM ? sum(p.Π_override[s, UN]) : 0.0 for s in eachindex(st)]; L = zeros(6)
    for s in EM, m in eachindex(s0k), i in eachindex(s0a)
        x = λ[i, m, s]; v = (1.0, s0a[i], s0a[i] + s0k[m])
        for h in 1:3; L[h] += x * v[h]; L[h+3] += x * qU[s] * v[h]; end
    end
    println(io, "work ", fl(L)); println(io, "leave ", death, " ", loss)
    println(io, "kol ", fl(g.kolmass[1:5]))
end
@printf("hand-to-mouth poor %.4f, with wealth %.4f | MPC 12m %.4f | moving %.4f a quarter | no second asset %.4f | tops %.1e %.1e\n",
        sum(g.hmass), sum(g.whmass), sum(g.mpc12mass), sum(λ .* s.Padj), sum(λ[:, 1, :]), sum(λ[:, end-1:end, :]), sum(λ[end-1:end, :, :]))
println("DONE")
