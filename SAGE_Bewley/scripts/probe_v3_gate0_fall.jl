# Gate 0 of the version 3 scoping note: version 2.1's fall in spending over six months out of work in France, G, with
# saving accounts counted as cash. The model and the measure are version 2.1's, and nothing is fitted here. Patience and
# its gap are those calibrate_quarterly.jl fitted to the HFCS's broad definition (run 52056140970, 27 December 2026:
# hand-to-mouth 0.1460 against 0.1389, gap 0.1365 against 0.1369). They are written over the calibration file of the
# runner's own checkout, which is thrown away, and never in a working copy.
#
#   julia --project=scripts/run_env scripts/probe_v3_gate0_fall.jl
get(ENV, "GITHUB_ACTIONS", "") == "true" || error("runs on GitHub only: it overwrites calibration_v5q_FR_G.txt in the checkout")
open(joinpath(@__DIR__, "calibration_v5q_FR_G.txt"), "w") do io
    println(io, "# saving accounts counted as cash, run 52056140970 (runner's copy only)")
    println(io, "beta_annual = 0.957000")
    println(io, "beta_gap_annual = 0.100000")
end
println("France, G, saving accounts counted as cash: patience 0.957, gap 0.100"); flush(stdout)
empty!(ARGS); append!(ARGS, ["FR", "G"])
include(joinpath(@__DIR__, "probe_v2_job_loss_six_months.jl"))
