# Can patience that differs within an education group bring the one-asset economy's untargeted moments closer to the data
# with the hand-to-mouth share held? The quarterly G economy is solved with one level of patience for everybody, at several
# levels, and each education cell's sums are printed. A cell made of two patience groups is then a weighted sum of two of
# these lines, so every mix can be read off without another solve (Carroll, Slacalek, Tokuoka and White 2017; Kaplan and
# Violante 2022, section 3). V3_START.md section 49 did this on the annual economy, where it moved little.
#
# What the mixing leaves out: the tax that pays for the floor and the hours a job asks are those of each solve, so they
# differ a little between the lines mixed. The budget gap and the tax are printed to show by how much.
#
#   julia --project=scripts/run_env scripts/probe_v2_patience_mix.jl CODE BETA[,BETA...]      (a solve takes 20 to 35 minutes on a runner)
include(joinpath(@__DIR__, "modular_workers.jl"))
using Printf
code = uppercase(ARGS[1])
cb = duration_config(country_config(code; config = "G", v3 = :v5m, S = false, A = false))
# liquid wealth over the cell's own median annual income, the points at which the distribution is printed
const XS = [0.0; 0.005; 0.01; 0.015; 0.02; 0.03; 0.04; 0.05; 0.065; 0.08; 0.1; 0.125; 0.15; 0.2; 0.25; 0.3; 0.4; 0.5; 0.7; 1.0; 1.5; 2.0; 3.0; 4.0]
# the share at or below q: at or under the lowest node, the mass that sits there
cdf_at(a, F, q) = q <= a[1] ? F[1] : q >= a[end] ? 1.0 : (k = searchsortedlast(a, q); F[k] + (F[k+1] - F[k]) * (q - a[k]) / (a[k+1] - a[k]))
println("x,", join(XS, ","))
println("row,code,beta,cell,share,mass,htm,mpc12,k1,k2,k3,k4,k5,median_income,mean_wealth,cdf...")
for βa in parse.(Float64, split(ARGS[2], ","))
    c = SAGEConfig(cb; beta_bar = βa^(1 / 4), beta_cell = (0.0, 0.0))
    t = @elapsed r = solve_economy(c; cache = false)
    cs = cells_of(c); a = r.agrid
    for g in 1:2
        P = r.pooled[g]; m = sum(P.mass); F = vec(sum(P.W, dims = 1)); F = F ./ F[end]
        y = 4 * cdf_quantile(YGRID, P.Y, 0.5)
        cdf = [cdf_at(a, F, x * y) for x in XS]
        println(join(["row", code, βa, g, cs[g].share, m, sum(P.hmass) / m, sum(P.mpc12mass) / m, (P.kolmass[1:5])..., y,
                      sum(diff([0.0; F]) .* a) / y, round.(cdf, digits = 5)...], ","))
    end
    @printf("# %s patience %.3f: htm %.4f | median/yr %.4f | MPC 12m %.4f | fall %.4f (quarter 1 %.4f, quarter 2 %.4f) | floor tax %.5f, budget gap %.1e | %.1f min\n",
            code, βa, r.hand_to_mouth_kvw, r.wealth_p50 / (4 * r.median_income), r.mpc12, r.fall_kolsrud, r.fall_q1, r.fall_q2, floor_tax_of(c), r.budget_gap, t / 60)
    flush(stdout)
end
println("DONE")
