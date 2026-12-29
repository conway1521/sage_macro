# Version 3, France, G: version 2.1 with one input changed, the quarterly rate from inactivity to work, taken at ages 25 to 54
# (data/labour/inactive_exit_prime_age.csv) instead of 15 to 74. The size of the inactive group stays at its target, so the
# flow into it is set again by duration_config, and so are job loss and the income process. Patience and its gap are refitted
# to version 2.1's targets with saving accounts counted as cash (HFCS 2021: hand-to-mouth, and its gap by education). The
# rate is written over the runner's own copy of duration_hazards.csv. No file of version 2.1 changes.
#
#   v3_refit_inactive.jl point RATE BETA GAP [smoke]      one solve: the targets and tests at this patience and gap
#   v3_refit_inactive.jl fall  RATE BETA GAP [smoke]      the fall on job loss there (probe_v3_loss_channels.jl)
#
# RATE may also be durations or oneyear: exits from unemployment by education as well (v3_exits.jl,
# data/labour/exits_by_education.py), which carry the ages 25 to 54 rate themselves.
#
# RATE is v3, or v21 for version 2.1's own rate: at patience 0.957 and gap 0.100 that must return run 52056140970
# (hand-to-mouth 0.1460, gap 0.1365, windfall 0.4698, fall as Kolsrud 0.1617).
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only: it overwrites inputs in the checkout")
length(ARGS) >= 4 || error("usage: point|fall v3|v21 BETA GAP [smoke]")
const V3_MODE, V3_RATE = ARGS[1], ARGS[2]
const V3_BETA, V3_GAP = parse(Float64, ARGS[3]), parse(Float64, ARGS[4])
const V3_SMOKE = length(ARGS) >= 5 && ARGS[5] == "smoke"
const V3_SET = V3_RATE in ("durations", "oneyear")
V3_MODE in ("point", "fall") && V3_RATE in ("v3", "v21", "durations", "oneyear") || error("usage: point|fall v3|v21 BETA GAP [smoke]")
let dir = joinpath(@__DIR__, "..", "..", "data", "labour"), f = joinpath(dir, "duration_hazards.csv")
    if V3_RATE == "v3"
        row = only(filter(l -> startswith(l, "FR,Y25-54,mean,"), readlines(joinpath(dir, "inactive_exit_prime_age.csv"))))
        v = parse(Float64, split(row, ",")[4]) / 100
        L = readlines(f); k = only(findall(l -> startswith(l, "FR,quarterly flow,inactive to employed,"), L))
        println("inactivity to work: ", split(L[k], ",")[4], " -> ", v); L[k] = "FR,quarterly flow,inactive to employed,$v,"
        write(f, join(L, "\n") * "\n")
    end
end
if V3_MODE == "fall"
    V3_SET && (ENV["SAGE_V3_EXITS"] = V3_RATE)
    ENV["SAGE_V3_BETA"] = string(V3_BETA); ENV["SAGE_V3_GAP"] = string(V3_GAP)
    empty!(ARGS); push!(ARGS, "base"); V3_SMOKE && push!(ARGS, "smoke")
    include(joinpath(@__DIR__, "probe_v3_loss_channels.jl"))
else
    include(joinpath(@__DIR__, "modular_workers.jl"))
    @eval using Printf
    @eval begin
        function hfcs(moment, group, sub)
            for ln in eachline(joinpath(@__DIR__, "..", "..", "data", "hfcs_targets.csv"))
                f = split(ln, ","); length(f) >= 6 && f[1:5] == [moment, "FR", "2021", group, sub] && return parse(Float64, f[6])
            end
            error("no HFCS $moment, $group, $sub")
        end
        H = "htm_model_broad_total"
        T_HTM = hfcs(H, "not_retired", "not retired"); T_GAP = hfcs(H, "education_nr", "below tertiary") - hfcs(H, "education_nr", "tertiary")
        ca = country_config("FR"; config = "G", v3 = :v5m, S = false, A = false)
        cb = duration_config(ca; entitle = false, nz = V3_SMOKE ? 3 : 7)
        V3_SMOKE && (cb = SAGEConfig(cb; na = 60, ne = 12))
        c = SAGEConfig(cb; beta_bar = V3_BETA^(1 / 4), beta_cell = ((V3_BETA - V3_GAP)^(1 / 4) - V3_BETA^(1 / 4), 0.0))
        V3_SET && include(joinpath(@__DIR__, "v3_exits.jl"))
        V3_SET && (c = Base.invokelatest(v3_exits, c, V3_RATE))
        @printf("inactivity to work %.5f | into inactivity %.5f %.5f | job loss %.5f %.5f\n", c.nuE, c.iotaE..., c.delta...)
        (V3_RATE != "v21") == (abs(c.nuE - 0.03053) > 1e-3) || error("the rate in the model is not the one asked for")
        t = @elapsed r = Base.invokelatest(solve_economy, c; cache = false)
        h = r.hand_to_mouth_kvw; g = r.hand_to_mouth_cell[1] - r.hand_to_mouth_cell[2]
        @printf("htm %.4f (%.4f), gap %.4f (%.4f) | median/yr %.4f | MPC 12m %.4f | fall Kolsrud %.4f | budget %.1e | %.1f min\n",
                h, T_HTM, g, T_GAP, r.wealth_p50 / (4 * r.median_income), r.mpc12, r.fall_kolsrud, r.budget_gap, t / 60)
        @printf("res,FR,G,%s,%.4f,%.4f,%.6f,%.6f,%.6f,%.6f,%s\n", V3_RATE, V3_BETA, V3_GAP, h - T_HTM, g - T_GAP, r.mpc12, r.fall_kolsrud,
                abs(h - T_HTM) < 0.01 && abs(g - T_GAP) < 0.03 ? "CALIBRATED" : "off")
        println("DONE")
    end
end
