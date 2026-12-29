# Version 3, a bound for the two-asset model. France, G, version 2.1 with one thing restated: the single asset stands for
# all net wealth, and every euro of it can be spent at once. One patience for both education groups is fitted to median net
# wealth over median disposable income, 2.955 years (HFCS 2021, not retired). Nothing else of version 2.1 changes, and no
# file of version 2.1 is touched. Locking part of the wealth away should only weaken it as a buffer, so the fall in spending
# found here is read as the smallest a two-asset model at the same wealth would give (an expectation, not a proof).
#
# The return, a year, real: deposit is version 2.1's 0.9861. wealth adds the measured premium of housing over bills, 0.0354
# (manual_inputs.csv, illiquid_premium, Jorda and co-authors 2019), so 1.0215, since most of net wealth is housing.
#
# READING, set before any run (30 December 2026). Study: a fall of 0.1127 over six months and a cut of 0.34 to 0.36 per
# euro lost, among job losers with about 3.3 months of income in cash (6,715 euros on 2,055 a month).
#   1. Fitted when the ratio is within 5 per cent of 2.955 and under 0.1 per cent of households sit at the top of the grid.
#   2. Fall at or below 0.1127: the evidence lies between this and version 2.1, and wealth can close the gap.
#      Fall above it: wealth cannot close the gap alone, and the two-asset design needs a second change.
#   3. Among losers with 2 to 4.5 months of income in cash, a cut per euro lost at or below 0.40: patience by itself makes
#      households use a buffer of the size seen. Above it, a smaller fall comes from holding more wealth than job losers have.
#
#   v3_net_wealth.jl point|fall deposit|wealth BETA [smoke]
#   v3_net_wealth.jl fall base 0.957                          control: version 2.1 itself (gap 0.100), with the cash band
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only")
length(ARGS) >= 3 || error("usage: point|fall deposit|wealth|base BETA [smoke]")
const NW_MODE, NW_RET, NW_BETA = ARGS[1], ARGS[2], parse(Float64, ARGS[3])
const NW_SMOKE = length(ARGS) >= 4 && ARGS[4] == "smoke"
NW_MODE in ("point", "fall") && NW_RET in ("deposit", "wealth", "base") || error("usage: point|fall deposit|wealth|base BETA [smoke]")
0 < NW_BETA < 1 || error("patience must be below one")
const NW_AMAX, NW_NA = 160.0, 500       # quarterly units (version 2.1: 16 and 300)
ENV["SAGE_V3_BETA"] = string(NW_BETA); ENV["SAGE_V3_GAP"] = NW_RET == "base" ? "0.100" : "0.0"
ENV["SAGE_V3_BAND"] = "2.0,4.5"
NW_RET == "base" || (ENV["SAGE_V3_WEALTH"] = "$(NW_RET),$(NW_AMAX),$(NW_NA)")
if NW_MODE == "fall"
    empty!(ARGS); push!(ARGS, "base"); NW_SMOKE && push!(ARGS, "smoke")
    include(joinpath(@__DIR__, "probe_v3_loss_channels.jl"))
else
    include(joinpath(@__DIR__, "modular_workers.jl"))
    @eval using Printf
    @eval begin
        T_NW = only(parse(Float64, split(l, ",")[6]) for l in eachline(joinpath(@__DIR__, "..", "..", "data", "hfcs_targets.csv"))
                    if startswith(l, "networth_to_disposable_income_ratio_of_medians,FR,2021,not_retired,"))
        ca = country_config("FR"; config = "G", v3 = :v5m, S = false, A = false)
        cb = duration_config(ca; entitle = false, nz = NW_SMOKE ? 3 : 7)
        c = SAGEConfig(cb; beta_bar = NW_BETA^(1 / 4), beta_cell = NW_RET == "base" ? ((NW_BETA - 0.1)^(1 / 4) - NW_BETA^(1 / 4), 0.0) : (0.0, 0.0))
        NW_RET == "base" || (include(joinpath(@__DIR__, "v3_wealth_config.jl")); c = Base.invokelatest(v3_wealth_config, c))
        NW_SMOKE && (c = SAGEConfig(c; na = 80, ne = 12))
        @printf("patience %.4f a year, return %.4f a year, product %.4f | grid %d points to %.0f\n", NW_BETA, c.R_one^4, NW_BETA * c.R_one^4, c.na, c.a_max); flush(stdout)
        t = @elapsed r = Base.invokelatest(solve_economy, c; cache = false)
        q = r.wealth_p50 / (4 * r.median_income)
        @printf("median wealth/yr %.4f (%.4f) | p90 %.1f of %.0f | htm %.4f | MPC 12m %.4f | fall Kolsrud %.4f | budget %.1e | %.1f min\n",
                q, T_NW, r.wealth_p90, c.a_max, r.hand_to_mouth_kvw, r.mpc12, r.fall_kolsrud, r.budget_gap, t / 60)
        @printf("res,FR,G,%s,%.5f,%.5f,%.5f,%.5f,%.5f,%s\n", NW_RET, NW_BETA, q, r.wealth_p90, r.mpc12, r.fall_kolsrud, abs(q / T_NW - 1) < 0.05 ? "FITTED" : "off")
        println("DONE")
    end
end
