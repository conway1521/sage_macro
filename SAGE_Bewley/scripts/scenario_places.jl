# One type of place of the country under a scenario: version 2's calibrated quarterly economy with E on (the three types of
# place of the degree of urbanisation, each its own economy under one national tax, as run_places_q.jl builds them), the
# place chosen solved at the baseline or at a scenario, and its results printed at full precision, one per line as
# `RESULT key value`, with the same keys as scenario_wellbeing.jl (the printing is the shared `print_scenario_results`
# of scenario_print.jl) and three more for the place. places_diff.py reads the logs of the three places and the three
# scenarios and aggregates them to the nation.
#
#   SAGE_DREAD_CHOICE=1 julia --project=scripts/run_env scripts/scenario_places.jl CODE SCENARIO PLACE [CFG]
#
#   CODE      FR, DE or IT
#   SCENARIO  base      the place as places_setup builds it
#             benefit   the entitled benefit raised by 10 per cent in every quarter of the spell (rrU_vec times 1.1)
#             jobloss   the chance of losing one's job (delta, both cells and every quarter) raised by 25 per cent
#             Both as scenario_wellbeing.jl defines them. The place keeps the lump-sum tax it has at the baseline, which is
#             the national total less its own insurance tax, so the household's tax is unchanged and the insurance gap is
#             the tax the scenario would need less the one held, as there.
#   PLACE     1 cities (DEG1), 2 towns and suburbs (DEG2), 3 rural areas (DEG3), in the order of `DEGURBA` in place_layer.jl
#   CFG       GA by default. S configurations are refused: the place layer's community channel and the families of S are
#             not part of this script (use run_places_q.jl and places_staged.jl for G+S).
#
# THE ORDER OF THINGS. `places_setup` is called once, on the baseline configuration with E on, and the scenario is applied to the
# place's configuration afterwards. The setup refits the places' flows to place data and finds the national tax; a scenario
# applied before it would be undone by the one and move the other. `places_setup` also holds global state in place_layer.jl
# (the national floor tax and tax base), so it is called once per process. Like run_places_q.jl the configuration is NOT passed
# through `floor_effort` first: `place_ref` finds each place's own job-effort levels, pinned in the place's configuration and
# so held at the baseline's by the scenarios, which is what the national scripts do for the nation.
#
# THE COMMUTE. The place's own mean one-way commute (minutes, of those who commute: Eurostat lfso_19plwk28, 2019,
# data/place/place_by_degurba.csv) goes to the account's commuting term.
#
# Run time: one place solve of G+A, a fraction of the national run of scenario_wellbeing.jl (the setup finds the national tax
# on all three places, which is cheap). The three places are three separate jobs for each of base, benefit and jobloss (nine
# per country), and places_diff.py aggregates: points per head weighted by `place_weight`, which is correct for points (they
# add across people), whereas shares and rates must be recomputed from their parts, not averaged.
include(joinpath(@__DIR__, "modular_workers.jl"))
include(joinpath(@__DIR__, "wellbeing_terms.jl"))
include(joinpath(@__DIR__, "scenario_print.jl"))
using Printf
length(ARGS) >= 3 || error("usage: scenario_places.jl CODE SCENARIO PLACE [CFG]  (SCENARIO: base, benefit, jobloss; PLACE: 1 cities, 2 towns and suburbs, 3 rural)")
code = uppercase(ARGS[1]); scen = lowercase(ARGS[2]); cfg = length(ARGS) >= 4 ? uppercase(ARGS[4]) : "GA"
scen in ("base", "benefit", "jobloss") || error("SCENARIO must be base, benefit or jobloss, got $scen")
pi_ = tryparse(Int, ARGS[3]); (pi_ !== nothing && pi_ in 1:3) || error("PLACE must be 1, 2 or 3, got $(ARGS[3])")
cfg in ("G", "GA") || error("CFG must be G or GA here (S configurations are refused), got $cfg")
hasA = occursin('A', cfg)
BENEFIT_RISE = 0.10          # the entitled benefit
JOBLOSS_RISE = 0.25          # the chance of losing one's job

hasA && get(ENV, "SAGE_DREAD_CHOICE", "0") != "1" && say("NOTE: SAGE_DREAD_CHOICE is not 1: dread is in wellbeing only where the calibration file has it in choices too")
c0 = quarterly_calibrated(code, cfg)
cE = SAGEConfig(c0; E = true, typology = :degurba, e_channels = (:composition, :access_q, :commute))      # as run_places_q.jl
st = places_setup(cE)
cp = st.cps[pi_]                                   # this place, financed nationally, its job's effort pinned
pname = string(st.places[pi_].name); pw = st.w[pi_]
UI0 = ui_only_tax_of(cp)                           # the insurance tax of this place's own labour chain
F0 = NAT_FLOOR_TAX[]                               # the national floor tax, inside the lump sum (the place's own `floor_tax_given` is zero)
ui_gap = 0.0
if scen == "base"
    c = cp
elseif scen == "benefit"
    isempty(cp.rrU_vec) && error("the benefit profile is empty: the economy has no entitled spell to raise")
    c = SAGEConfig(cp; rrU_vec = (1 + BENEFIT_RISE) .* cp.rrU_vec)
    isempty(cp.rrU_pub_vec) && error("the public part of the benefit profile is empty: the budget gap cannot be computed")
    cneed = SAGEConfig(c; rrU_pub_vec = cp.rrU_pub_vec .+ BENEFIT_RISE .* cp.rrU_vec)
    global ui_gap = ui_only_tax_of(cneed) - UI0
else
    c1 = SAGEConfig(cp; delta = ntuple(g -> (1 + JOBLOSS_RISE) * cp.delta[g], 2))
    need = ui_only_tax_of(c1)
    c = SAGEConfig(c1; lumptax = cp.lumptax + UI0 - need)          # the households pay the baseline's total
    global ui_gap = need - UI0
end
say(@sprintf("%s %s, scenario %s, place %d (%s, weight %.4f) | dread %s, search %s | insurance tax held %.6f, national floor tax %.6f, lump sum %.6f",
             code, cfg, scen, pi_, pname, pw, hasA ? string(c.dread_mode) : "off", (hasA && c.search) ? "on" : "off", UI0, F0, c.lumptax))

cm = commute_minutes_place(code, pi_)
r = _solve(c, nothing; disk = false, any_thresholds = true)
t = account_terms(code, cfg, c, r, true; commute_min = cm)

print_scenario_results(code, cfg, scen, c, r, t, UI0, F0, ui_gap)
res("place_index", pi_)
res("place_weight", pw)
res("place_name", replace(pname, ' ' => '_'))
res("place_commute_minutes", cm)
say("DONE")
