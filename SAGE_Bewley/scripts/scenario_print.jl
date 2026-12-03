# The RESULT lines of a scenario run, shared by scenario_wellbeing.jl (the national economy) and scenario_places.jl (one
# place of it), so that both print the same keys in the same order and scenario_diff.py and places_diff.py read either.
# Nothing here solves an economy: `print_scenario_results` reads a solved one (`r`) and its account (`t`, from
# `account_terms` in wellbeing_terms.jl). Load modular_workers.jl and wellbeing_terms.jl first.
using Printf
say(x...) = (println(x...); flush(stdout))
res(k, v::Real) = say("RESULT ", k, " ", Float64(v) |> repr)
res(k, v) = say("RESULT ", k, " ", v)

"""
    print_scenario_results(code, cfg, scen, c, r, t, UI0, F0, ui_gap)

Print one economy's results as `RESULT key value`, one per line: the standard outcomes, the budget (`UI0` the insurance
tax held, `F0` the floor's tax held, `ui_gap` the insurance's gap), the wellbeing account and the decision utility.
"""
function print_scenario_results(code, cfg, scen, c, r, t, UI0, F0, ui_gap)
    hasS = occursin('S', cfg); hasA = occursin('A', cfg)
    res("code", code); res("cfg", cfg); res("scenario", scen)
    res("dread_mode", hasA ? string(c.dread_mode) : "off")
    res("search_on", (hasA && c.search) ? 1 : 0)
    # the standard outcomes
    res("out_of_work_share", r.unemployment)
    res("unemployed_share", t.u)
    res("inactive_share", t.uN)
    res("employed_share", 1 - r.unemployment)
    res("unemployment_rate", t.u / (t.u + 1 - r.unemployment))                 # the unemployed (U and L) over the labour force, as the calibration defines it
    res("months_out_of_work_36", r.nonemp.months36)                           # after job loss, through every state out of work, capped at 36 months
    res("months_out_of_work_48", r.nonemp.months48)
    res("hand_to_mouth", r.hand_to_mouth_kvw)
    res("hand_to_mouth_4wk", r.hand_to_mouth)
    hasS && res("participation_rate", r.rate)
    res("consumption", r.consumption)
    res("consumption_cell1", r.consumption_cell[1]); res("consumption_cell2", r.consumption_cell[2])
    res("consumption_employed", r.consumption_status[1]); res("consumption_out_of_work", r.consumption_status[2])
    res("mean_income", r.mean_income); res("mean_labour_income", r.mean_labour_income); res("median_income", r.median_income)
    res("mpc", r.mpc); res("mpc12", r.mpc12); res("fall_kolsrud", r.fall_kolsrud)
    (hasA && c.search) && (res("search_cost_out", t.xs); res("chance_of_finding_work_U1_cell1", r.search_exit[1][1]); res("chance_of_finding_work_U1_cell2", r.search_exit[2][1]))
    # the budget
    res("tax_lump_sum_total", r.lumptax)
    res("tax_insurance_held", UI0); res("tax_floor_held", F0)
    res("floor_outlay", r.floor_outlay)
    res("budget_gap_floor", r.budget_gap)
    res("budget_gap_ui", ui_gap)
    res("budget_gap", r.budget_gap + ui_gap)
    # the wellbeing account, per head and year
    for (k, term, p, s, n) in t.rows
        res("term_" * k * "_points", p); res("term_" * k * "_share", s)
    end
    res("account_u", t.u); res("account_gap_unemployed", t.g)
    isnan(t.gN) || res("account_gap_inactive", t.gN)
    if hasA
        res("dread_ce_all", t.xall); res("dread_ce_in_work", t.xE); res("dread_ce_out_of_work", t.xO)
    end
    isnan(t.xb) || res("belonging_ce_all", t.xb)
    # the decision utility: expected value per head and its parts, overall, by cell and by status (employed, out of work)
    w = r.welfare
    res("welfare_gamma", SAGEBewley.SAGEParams().γ)
    res("welfare_V", w.V); res("welfare_Vc", w.Vc); res("welfare_Ve", w.Ve); res("welfare_Vb", w.Vb); res("welfare_Vd", w.Vd); res("welfare_Vk", w.Vk)
    for g in 1:2
        res("welfare_cell$(g)_V", w.cell[g].V); res("welfare_cell$(g)_Vc", w.cell[g].Vc)
        res("welfare_status$(g)_V", w.status[g].V); res("welfare_status$(g)_Vc", w.status[g].Vc)
    end
end
