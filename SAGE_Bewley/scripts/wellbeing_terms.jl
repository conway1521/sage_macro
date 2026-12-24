# The terms of the wellbeing account (wellbeing_account.jl), as functions, so that the account and the scenario
# comparison (scenario_wellbeing.jl) compute them from one place. Nothing here solves an economy: `account_terms`
# reads a solved one. The bridge, the evidence and the choices behind each term are documented in
# wellbeing_account.jl, which includes this file.
#
# Load the modular stack first (modular_workers.jl): the functions below use its configuration and cell helpers at
# call time.
using Printf
const BY = 1.96105
pts(x) = BY * log(1 - x)                  # a share of consumption lost, in points
shr(g) = 1 - exp(-g / BY)                 # a gap in points, as a share of consumption
DATA = joinpath(@__DIR__, "..", "..", "data")

function ess_gap(code)
    for l in eachline(joinpath(DATA, "validation", "ess_life_satisfaction.csv"))
        f = split(l, ',')
        length(f) >= 4 && f[1] == code && occursin("same income decile", l) && occursin(",unemployed,", l) && return -parse(Float64, f[end-2])
    end
    error("no ESS gap for $code")
end
function pm25(code)
    iso = Dict("FR" => "FRA", "DE" => "DEU", "IT" => "ITA")[code]
    rows = [split(l, ',') for (k, l) in enumerate(eachline(joinpath(DATA, "environment", "oecd_pm25_tl2.csv"))) if k > 1]
    rows = [r for r in rows if r[1] == iso]
    yr = maximum(parse(Int, r[4]) for r in rows)
    nat = only(parse(Float64, r[5]) for r in rows if r[2] == iso && parse(Int, r[4]) == yr)
    reg = [parse(Float64, r[5]) for r in rows if r[2] != iso && parse(Int, r[4]) == yr]
    (year = yr, national = nat, lo = minimum(reg), hi = maximum(reg), n = length(reg))
end
function commute_minutes(code)
    v = Float64[]; w = Float64[]
    tab = [split(l, ',') for (k, l) in enumerate(eachline(joinpath(DATA, "place", "place_by_degurba.csv"))) if k > 1]
    for d in ("DEG1", "DEG2", "DEG3")
        m = [parse(Float64, r[5]) for r in tab if r[1] == "commute_mean_minutes" && r[2] == code && r[3] == d]
        s = [parse(Float64, r[5]) for r in tab if r[1] == "pop_share" && r[2] == code && r[3] == d]
        (isempty(m) || isempty(s)) && continue
        push!(v, m[1]); push!(w, s[1])
    end
    isempty(v) ? NaN : sum(v .* w) / sum(w)
end
# the mean one-way commute of one type of place (1 cities DEG1, 2 towns and suburbs DEG2, 3 rural areas DEG3, the order of
# `DEGURBA` in place_layer.jl), minutes, of those who commute (Eurostat lfso_19plwk28, 2019)
function commute_minutes_place(code, i)
    tab = [split(l, ',') for (k, l) in enumerate(eachline(joinpath(DATA, "place", "place_by_degurba.csv"))) if k > 1]
    m = [parse(Float64, r[5]) for r in tab if r[1] == "commute_mean_minutes" && r[2] == code && r[3] == "DEG$i"]
    isempty(m) ? NaN : m[1]
end
# the inactive's own gap (version 2): ESS, the working-age inactive by main activity pooled (not looking, sick or
# disabled, retired under 65, housework and care) against employees on unlimited contracts at the same income decile
# (data/validation/ess_life_satisfaction_inactive.csv; V3_START.md section 136)
function ess_gap_inactive(code)
    for l in eachline(joinpath(DATA, "validation", "ess_life_satisfaction_inactive.csv"))
        f = split(l, ',')
        length(f) >= 4 && f[1] == code && occursin("the four together", l) && return -parse(Float64, f[end-2])   # the group's name holds a comma
    end
    error("no ESS gap for the inactive in $code")
end

"""
    account_terms(code, cfg, c, r, Q)

The account's terms on one solved economy `r` of configuration `c` (`Q`: the version 2 quarterly economy). Returns
`rows`, a vector of (key, term, points per head and year, share of consumption, note), and the pieces they are
built from: `u` (the unemployed, U and L, as a share of households; with Q the inactive are taken out), `uN` (the
inactive share, zero without Q), `uOut` (out of work as `r.unemployment` counts it), `g` and `gN` (the ESS gaps),
`xs` (the search cost, a share of consumption of those out of work), `xall`, `xE`, `xO` (dread's consumption
equivalent, everyone, in work, out of work), `xb` (the model's own belonging, NaN without S) and `pm` (PM2.5).
`commute_min` is the mean one-way commute in minutes of those who commute, by default the country's (`commute_minutes`,
population-weighted over the types of place); a place economy passes its own type of place's.
"""
function account_terms(code, cfg, c, r, Q; commute_min = nothing)
    hasS = occursin('S', cfg); hasA = occursin('A', cfg)
    u = r.unemployment; uOut = u; uN = 0.0
    # version 2 has the inactive state N, which `unemployment` counts as out of work; the ESS gap is measured among the
    # unemployed, so the term covers the unemployed (U and L) and the inactive share is shown beside it
    if Q
        P = r.pooled; cs_ = cells_of(c); st = stypes(params_of(SAGEConfig(c; effort_mode = :free, tax_mode = :lump, lumptax = 0.0), cs_[1])[1])
        uN = sum(cs_[g].share * sum(P[g].mass[st .=== :N]) for g in 1:2) / sum(cs_[g].share * sum(P[g].mass) for g in 1:2)
        u = u - uN
    end
    rows = Tuple{String,String,Float64,Float64,String}[]          # key, term, points per head (central), share of consumption, note
    row!(k, t, p, s, n) = push!(rows, (k, t, p, s, n))
    # Being out of work: the measured gap is the whole cost beyond income (it is measured among the unemployed
    # looking for work, so it holds the strain of searching); the model's search cost is shown as a part of it and
    # the rest beside it, so nothing is counted twice (agreed by the user, 17 October; V3_START.md section 108).
    g = ess_gap(code)
    xs = (hasA && c.search) ? r.search_cost_out : 0.0
    xall = NaN; xE = NaN; xO = NaN; gN = NaN; xb = NaN
    if hasA
        # dread enters the choices of everyone facing a change of status next year, in work and out of it (the methods
        # review of 18 October): its consumption equivalent averaged over the population, and shown by status
        P = r.pooled; cs_ = cells_of(c); em = r.employed
        msum(f, mk) = sum(cs_[g_].share * sum(getfield(P[g_], f)[mk]) for g_ in 1:2)
        xall = msum(:xmass, trues(length(em))) / msum(:mass, trues(length(em)))
        xE = msum(:xmass, em) / msum(:mass, em); xO = msum(:xmass, .!em) / msum(:mass, .!em)
        row!("dread", "A  dread of a change of status", pts(xall), xall, @sprintf("%.4f of consumption in work, %.4f out of work", xE, xO))
        # the same, split by status: each status's equivalent converted as the total is, times its share of households
        # (the sum differs a little from the total row because the conversion is concave)
        shE = sum(cs_[g_].share * sum(P[g_].mass[em]) for g_ in 1:2) / sum(cs_[g_].share * sum(P[g_].mass) for g_ in 1:2)
        row!("dread_in_work", "     of which in work", shE * pts(xE), shE * xE, @sprintf("%.4f of consumption, on %.4f of households", xE, shE))
        row!("dread_out_of_work", "     of which out of work", (1 - shE) * pts(xO), (1 - shE) * xO, @sprintf("%.4f of consumption, on %.4f of households", xO, 1 - shE))
    end
    row!("unemployed_beyond_income", "A  out of work beyond income", -u * g, u * shr(g), @sprintf("gap %.2f points a person (ESS); at 0.8: %.4f per head", g, -u * 0.8))
    if Q
        gN = ess_gap_inactive(code)
        row!("inactive_beyond_income", "A  inactive (N) beyond income", -uN * gN, uN * shr(gN), @sprintf("gap %.2f points a person (ESS, the working-age inactive pooled), on %.4f inactive", gN, uN))
    end
    if xs > 0
        gs = -pts(xs)
        row!("job_search", "     of which job search", u * pts(xs), u * xs, @sprintf("%.2f points a person out of work (%.4f of their consumption)%s", gs, xs, gs > g ? ": ABOVE the measured gap" : ""))
        row!("unemployed_rest", "     of which the rest", -u * max(g - gs, 0.0), u * shr(max(g - gs, 0.0)), @sprintf("%.2f points a person out of work", max(g - gs, 0.0)))
    end
    if hasS
        row!("taking_part", "S  taking part", r.rate * 0.068, -r.rate * shr(0.068), @sprintf("0.055 to 0.081 points a participant: %.4f to %.4f per head", r.rate * 0.055, r.rate * 0.081))
        # the model's own belonging, for comparison (the review): the share of consumption, every year, that losing the
        # belonging part of lifetime value would cost (welfare_ce's formula), per head and per participant
        γu = SAGEBewley.SAGEParams().γ
        xb = 1 - (1 - r.welfare.Vb / r.welfare.Vc)^(1 / (1 - γu))        # positive: what belonging is worth
    end
    pm = pm25(code); ex = pm.national - 5.0
    row!("air_quality", "E  air quality (PM2.5 above 5)", pts(ex * 0.0055), ex * 0.0055,
         @sprintf("%.1f µg/m³ in %d; 0.3%% to 0.8%%: %.4f to %.4f points; regions %.1f to %.1f µg/m³ (%d)", pm.national, pm.year,
                  pts(ex * 0.003), pts(ex * 0.008), pm.lo, pm.hi, pm.n))
    # E, commuting (Stutzer and Frey 2008, Scandinavian Journal of Economics 110(2), 339-366, GSOEP 1985-2003 with individual
    # fixed effects, Table 1 column 2 of the published version, life satisfaction 0 to 10): the change in satisfaction from
    # a one-way commute of m minutes is dU(m) = -0.0054 m + 0.000035 m^2 (one hour: -0.200). The working-paper version (IZA
    # discussion paper 1278) gave -0.0037 m + 0.000016 m^2 on a shorter panel. The paper leaves income out of the regression,
    # so this is the cost net of any higher pay. Dickerson, Hole and Munford (2014) find no effect, so it is an upper bound. It is the employed share times the
    # loss at the mean commute, converted to a share of consumption by the same inverse bridge as the other rows. Under a
    # job-loss scenario it moves only because fewer people commute. The ESS gap of the unemployed is measured against people
    # in work who already bear their commute, so its change under job loss is within the gap: it is reported, not added.
    cm = commute_min === nothing ? commute_minutes(code) : Float64(commute_min)
    if isfinite(cm)
        gc = 0.0054 * cm - 0.000035 * cm^2          # minus dU(m): the points lost per person in work
        shE_c = 1 - r.unemployment                  # the employed share of households
        row!("commuting", "E  commuting (Stutzer and Frey 2008)", -shE_c * gc, shE_c * shr(gc),
             @sprintf("%.1f minutes one way, %.3f points a person in work, on %.4f of households (upper bound)", cm, gc, shE_c))
    end
    (rows = rows, u = u, uN = uN, uOut = uOut, g = g, gN = gN, xs = xs, xall = xall, xE = xE, xO = xO, xb = xb, pm = pm)
end
