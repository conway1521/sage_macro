import marimo

app = marimo.App(width="medium", app_title="SAGE: a household economy that cares about more")


@app.cell
def _():
    import json
    import math

    import altair as alt
    import marimo as mo
    import pandas as pd

    return alt, json, math, mo, pd


@app.cell
def _(json, mo):
    def _load():
        path = str(mo.notebook_location() / "public" / "results.json")
        if path.startswith("http"):  # in the browser
            from pyodide.http import open_url

            return json.loads(open_url(path).read())
        with open(path) as f:
            return json.load(f)

    R = _load()
    NAMES = {"DE": "Germany", "FR": "France", "IT": "Italy"}
    return NAMES, R


@app.cell
def _(mo):
    mo.md(r"""
    # SAGE: a household economy that cares about more

    Most models used to judge economic policy count two things as welfare, consumption and leisure. SAGE keeps the
    standard model and adds three things people also care about, each of which can be switched on or off below. The
    question is what changes in how households behave, and in what a shock or a policy costs them.

    <style>@media (max-width: 767px) { h1 { padding-top: 2.5rem; } }</style>
    """)
    return


@app.cell
def _(AQUA, BLUE, ORANGE, R, alt, finish, math, mo, pd):
    _countries = {"FR": "France", "DE": "Germany", "IT": "Italy"}
    _parts = {"lost consumption and financing": ["lost consumption", "financing the benefits"],
              "out of work, beyond income": ["out of work, beyond income"],
              "dread": ["dread, in work", "dread, out of work"]}
    _s = pd.DataFrame(R["scenarios"])
    _s = _s[_s.scenario == "risk of job loss up 25 per cent"]
    _rows = []
    for _c, _n in _countries.items():
        _q, _start = _s[_s.country == _c], 0.0
        for _i, (_part, _terms) in enumerate(_parts.items()):
            _v = -float(_q[_q.term.isin(_terms)].value.sum())
            _rows.append(dict(country=_n, part=_part, order=_i, cost=_v, start=_start, end=_start + _v, mid=_start + _v / 2))
            _start += _v
    _df = pd.DataFrame(_rows)
    _y = alt.Y("country:N", sort=list(_countries.values()), title=None)
    _x = alt.X("start:Q", title="cost in points of life satisfaction, per head and year", axis=alt.Axis(tickCount=6, format=".2f"))
    _tip = ["country:N", "part:N", alt.Tooltip("cost:Q", format=".3f")]
    _bars = alt.Chart(_df).mark_bar(size=30, stroke="white", strokeWidth=2).encode(
        y=_y, x=_x, x2="end:Q", tooltip=_tip,
        color=alt.Color("part:N", scale=alt.Scale(domain=list(_parts), range=[BLUE, ORANGE, AQUA])))
    # a value inside each segment wide enough to hold it, and beside the bar otherwise (only ever the last segment)
    _in = _df[_df.cost >= 0.0045]
    _labels = [alt.Chart(_in[_in.order == 0]).mark_text(color="white").encode(y=_y, x="mid:Q", text=alt.Text("cost:Q", format=".3f"), tooltip=_tip),
               alt.Chart(_in[_in.order > 0]).mark_text(color="#1a1a1a").encode(y=_y, x="mid:Q", text=alt.Text("cost:Q", format=".3f"), tooltip=_tip),
               alt.Chart(_df[(_df.cost < 0.0045) & (_df.order == 2)]).mark_text(align="left", dx=5, color="#444444").encode(
                   y=_y, x="end:Q", text=alt.Text("cost:Q", format=".3f"), tooltip=_tip)]
    _chart = finish(alt.layer(_bars, *_labels).properties(
        width="container", height=140, title=alt.Title("What a lasting rise in the risk of job loss costs", subtitle="risk up by a quarter, gain and agency on")))
    _pct = {_n: f"{100 * (1 - math.exp(-_df[_df.country == _n].cost.sum() / 1.961)):.1f}" for _n in _countries.values()}
    mo.vstack([
        mo.md(r"""
    ## The result in one chart

    When the risk of losing one's job rises by a quarter and stays there, **between a third and a half of the cost to
    wellbeing is beyond income**. A model that counts consumption alone would miss it.
    """),
        mo.as_html(_chart).style({"width": "100%", "max-width": "640px"}),  # narrows with the screen
        mo.md(f"""
    **What a point means.** The bars are in points of life satisfaction on the usual 0 to 10 scale, averaged over everyone
    and counted per year. Losing 1 per cent of consumption costs about 0.02 points (HM Treasury 2021), so each whole bar is
    as costly as everyone losing {_pct["France"]} per cent of their consumption in France, {_pct["Germany"]} per cent in Germany and
    {_pct["Italy"]} per cent in Italy. The averages look small because few people are hit. Someone unemployed reports about
    one point less than an employee at the same level of income.

    **What the parts are.**

    - **Lost consumption and financing** is what households no longer spend, and the cost of paying the extra benefits. The
      model works out both.
    - **Out of work, beyond income** is that gap of about one point, estimated from the European Social Survey, times the
      rise in unemployment in the model. People out of the labour force carry a smaller gap of their own, 0.14 to 0.24
      points.
    - **Dread** is the fear of a bad change in one's job situation over the coming year. The model works it out from how far
      consumption would fall.

    **How far to trust it.** Dread is the least certain part, because the model makes consumption fall too far when a job is
    lost (section 6). Without any dread, the share beyond income is still 30 to 38 per cent. That rests on the survey gap alone, which
    compares different people at one time, so part of it may reflect who becomes unemployed.
    """),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. The model in brief

    **Households.** Each household faces an uncertain income, can lose its job and find another, and cannot insure itself
    except by saving. It holds one liquid asset $a$, cannot borrow, and decides every quarter how much to consume and how
    much to keep. This is the standard heterogeneous-household economy of Aiyagari (1994) and Huggett (1993):

    $$V(a, s) = \max_{c,\,a'} \; u(c, \ell) + \beta \, \mathbb{E}\left[ V(a', s') \mid s \right],
    \qquad c + a' = R\,a + y(s), \qquad a' \ge 0$$

    The state $s$ holds the household's productivity and whether it is in work, out of work (and for how long) or
    inactive. Households differ in education, which sets their income risk, their risk of losing a job and their patience.

    **Four dimensions.** Gain is the model above. The other three are added to it:

    | | What it adds | What it lets households do |
    |:---|:---|:---|
    | **G**ain | Income, work, benefits and saving | Consume and save |
    | **S**olidarity | Taking part in community life is worth more when others do | Choose whether to take part |
    | **A**gency | Fear of losing one's job (dread), and control over finding one | Save against the fear, choose how hard to search |
    | **E**nvironment | Where one lives: access to work, commuting, air quality | Live with a different labour market in each type of place |

    **Data.** The model is calibrated separately to Germany, France and Italy. Benefits follow each country's rules
    (OECD TaxBEN), spells out of work follow the Labour Force Survey, and wealth follows the Household Finance and
    Consumption Survey (HFCS). Every parameter is a published estimate, fitted to a named moment, or a stated
    normalisation.

    **Boundaries.** The interest rate and wages are fixed, and there is no housing or other illiquid wealth.
    """)
    return


@app.cell
def _(NAMES, mo):
    country = mo.ui.dropdown({v: k for k, v in NAMES.items()}, value="Germany", label="Country")
    on_S = mo.ui.switch(label="S, solidarity")
    on_A = mo.ui.switch(value=True, label="A, agency")
    on_E = mo.ui.switch(label="E, environment")
    status = mo.ui.dropdown({"in work": 0, "out of work and looking": 1}, value="in work", label="Choices of households")
    controls = mo.hstack([country, on_S, on_A, on_E, status], justify="start", gap=2, wrap=True)
    return controls, country, on_A, on_E, on_S, status


@app.cell
def _():
    BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8a8a8a"
    W, H = 262, 200

    def finish(ch):
        return (
            ch.properties(usermeta={"embedOptions": {"actions": False}})
            .configure_view(stroke=None)
            .configure_axis(grid=True, gridColor="#e6e6e6", gridOpacity=0.6, domainColor="#bdbdbd", tickColor="#bdbdbd",
                            labelColor="#666666", titleColor="#666666", titleFontWeight="normal", labelFontSize=11, titleFontSize=11)
            .configure_legend(orient="bottom", title=None, labelColor="#666666", labelFontSize=11, symbolStrokeWidth=2, direction="vertical")
            .configure_title(anchor="start", fontSize=13, fontWeight=600, subtitleFontSize=11, subtitleColor="#666666", color="#333333")
        )

    return AQUA, BLUE, GREY, H, ORANGE, W, finish


@app.cell
def _(BLUE, H, ORANGE, W, alt, finish, label_on, pd):
    EDU = ["below tertiary", "tertiary"]

    def curves(x_new, x_old, key, col, title, sub, y, fmt=".2f", xmax=1.0, scale=1.0, show_old=True):
        """A choice against wealth, by education: the chosen economy (solid) and gain alone (dashed)."""
        rows = []
        for which, d in ((label_on, x_new), ("G alone", x_old)):
            if which == "G alone" and (not show_old or label_on == "G"):
                continue
            for edu, k in zip(EDU, ("low", "high")):
                for w, v in zip(d["wealth"], d[k][key][col]):
                    if w <= xmax and v is not None:
                        rows.append(dict(wealth=w, value=v * scale, education=edu, economy=which))
        df = pd.DataFrame(rows)
        dash = alt.StrokeDash("economy:N", scale=alt.Scale(domain=[label_on, "G alone"], range=[[1, 0], [5, 4]]),
                              legend=None if (not show_old or label_on == "G") else alt.Legend())
        line = alt.Chart(df).mark_line(strokeWidth=2).encode(
            x=alt.X("wealth:Q", title="liquid wealth, years of mean income", axis=alt.Axis(tickCount=5)),
            y=alt.Y("value:Q", title=y, axis=alt.Axis(tickCount=5, format=fmt), scale=alt.Scale(zero=False)),
            color=alt.Color("education:N", scale=alt.Scale(domain=EDU, range=[BLUE, ORANGE])), strokeDash=dash)
        hover = alt.Chart(df).mark_point(size=90, opacity=0, filled=True).encode(
            x="wealth:Q", y="value:Q", color=alt.Color("education:N", scale=alt.Scale(domain=EDU, range=[BLUE, ORANGE])),
            tooltip=[alt.Tooltip("economy:N"), alt.Tooltip("education:N"), alt.Tooltip("wealth:Q", format=".2f", title="wealth"),
                     alt.Tooltip("value:Q", format=fmt, title=title)])
        return finish((line + hover).properties(width=W, height=H, title=alt.Title(title, subtitle=sub)))

    return (curves,)


@app.cell
def _(country, mo, on_A, on_E, on_S, status):
    # the same switches again, kept in view while scrolling
    mo.sidebar(mo.vstack([country, on_S, on_A, on_E, status]))
    return


@app.cell
def _(country):
    cc = country.value
    return (cc,)


@app.cell
def _(country, mo):
    mo.vstack([
        mo.md("""
    ## 2. The base model against the data

    Start by choosing a country here, and that choice of country carries through the rest of the page.
    """),
        country,
    ])
    return


@app.cell
def _(NAMES, ORANGE, BLUE, R, W, alt, cc, finish, mo, pd):
    Y = R["main"].get(f"{cc}_G_at_G")
    mo.stop(Y is None, mo.md("The fitted economy is not in the results file yet."))
    _d = pd.DataFrame(R["data"][cc]); _m = Y["moments"]

    def _get(moment, group):
        r = _d[(_d.moment == moment) & (_d.group == group)].iloc[0]
        return r.value, r.se

    _h, _r, _nr = "htm_model_narrow_total", "liquid_kvw_to_disposable_income_ratio_of_medians", "not retired"

    def _pair(rows, title, sub, fmt=".0%"):
        df = pd.DataFrame([dict(what=w, source=s, value=v, lo=lo, hi=hi) for w, mod, (v0, se) in rows
                           for s, v, lo, hi in (("model", mod, mod, mod), ("data", v0, v0 - 1.96 * se, v0 + 1.96 * se))])
        order = [r[0] for r in rows]
        base = alt.Chart(df).encode(y=alt.Y("what:N", sort=order, title=None, axis=alt.Axis(labelLimit=190)),
                                    color=alt.Color("source:N", scale=alt.Scale(domain=["model", "data"], range=[BLUE, ORANGE])))
        ci = base.transform_filter("datum.source == 'data'").mark_rule(strokeWidth=2).encode(x=alt.X("lo:Q", title=None, axis=alt.Axis(format=fmt, tickCount=5)), x2="hi:Q")
        pt = base.mark_point(size=90, filled=True, opacity=1).encode(x=alt.X("value:Q", scale=alt.Scale(zero=True)), shape=alt.Shape("source:N", scale=alt.Scale(domain=["model", "data"], range=["circle", "diamond"])),
                                                         tooltip=["what:N", "source:N", alt.Tooltip("value:Q", format=".3f")])
        return finish((ci + pt).properties(width=W, height=38 * len(rows) + 10, title=alt.Title(title, subtitle=sub)))

    _fitted = [("hand to mouth, all", _m["hand_to_mouth"], _get(_h, _nr)),
               ("hand to mouth, below tertiary", _m["hand_to_mouth_low"], _get(_h, "below tertiary")),
               ("hand to mouth, tertiary", _m["hand_to_mouth_high"], _get(_h, "tertiary"))]
    _wealth = [("all", _m["median_ratio"], _get(_r, _nr)), ("below tertiary", _m["median_ratio_low"], _get(_r, "below tertiary")), ("tertiary", _m["median_ratio_high"], _get(_r, "tertiary"))]
    _mpc = [("all households", _m["mpc12"], _get("mpc_mean", _nr))] + [
        (f"wealth quintile {i + 1}", Y["mpc_quintile"][i], _get("mpc_mean", f"Q{i + 1}")) for i in range(5)]
    # the whole distribution of liquid wealth: percentiles over the median income, and the Lorenz curve
    _q = [(int(r.moment.split("_p")[1][:2]), r.value) for r in _d[_d.moment.str.match(r"liquid_kvw_p\d\d_")].itertuples()]
    _pq = pd.DataFrame([dict(p=k, value=Y["percentiles"][k - 1] / _m["median_income"], source="model") for k in range(1, 91)]
                       + [dict(p=k, value=v, source="data") for k, v in sorted(_q) if k <= 90])
    _lz = [(int(r.moment.split("lorenz")[1]), r.value) for r in _d[_d.moment.str.match(r"liquid_kvw_pos_lorenz")].itertuples()]
    _lq = pd.DataFrame([dict(p=i, value=v, source="model") for i, v in enumerate(Y["lorenz"])] + [dict(p=0, value=0.0, source="data")]
                       + [dict(p=k, value=v, source="data") for k, v in sorted(_lz)] + [dict(p=100, value=1.0, source="data")])

    def _dist(df, title, sub, y, fmt, xt):
        c = alt.Chart(df).encode(x=alt.X("p:Q", title=xt, axis=alt.Axis(tickCount=5)), y=alt.Y("value:Q", title=y, axis=alt.Axis(format=fmt, tickCount=5)),
                                 color=alt.Color("source:N", scale=alt.Scale(domain=["model", "data"], range=[BLUE, ORANGE])),
                                 tooltip=["source:N", alt.Tooltip("p:Q", title="percentile"), alt.Tooltip("value:Q", format=".3f")])
        return finish((c.mark_line(strokeWidth=2) + c.transform_filter("datum.source == 'data'").mark_point(size=60, filled=True, opacity=1)).properties(
            width=W, height=200, title=alt.Title(title, subtitle=sub)))

    _dc = _dist(_pq, "Tested: liquid wealth by percentile", "over median disposable income, up to the 90th", "years of median income", ".1f", "percentile of households")
    _dl = _dist(_lq, "Tested: concentration", "share of liquid wealth held by the poorest", "share of liquid wealth", ".0%", "per cent of households, poorest first")
    _ml, _mh, _dl_, _dh = _m["median_ratio_low"], _m["median_ratio_high"], _get(_r, "below tertiary")[0], _get(_r, "tertiary")[0]
    _edu = (f"The order by education is also reversed: median liquid wealth is {_ml:.2f} years of income below tertiary education and {_mh:.2f} with it, against {_dl_:.2f} and {_dh:.2f} in the survey."
            if _ml > _mh else f"The median with tertiary education is {_mh:.2f} years of income, against {_dh:.2f} in the survey.")
    _mpcs = [R["main"][f"{_c}_G_at_G"]["moments"]["mpc12"] for _c in NAMES]
    _htms = [R["main"][f"{_c}_G_at_G"]["moments"]["hand_to_mouth"] for _c in NAMES]
    _w = Y["windfall"]
    _years = pd.DataFrame([dict(year=f"year {k + 1}", share=sum(_w[4 * k : 4 * k + 4])) for k in range(5)])
    _yb = alt.Chart(_years).encode(x=alt.X("year:N", title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y("share:Q", title="share spent", axis=alt.Axis(format=".0%", tickCount=5)))
    _yc = finish((_yb.mark_bar(color=BLUE, cornerRadiusEnd=3, size=30) + _yb.mark_text(dy=-8, color="#444444").encode(text=alt.Text("share:Q", format=".0%"))).properties(
        width=W, height=200, title=alt.Title("A windfall, year by year", subtitle="Norwegian lotteries: 52% in the first year, about 90% over five")))
    mo.vstack([
        mo.md(f"""
    ### Against the data

    Here gain alone is fitted to {NAMES[cc]}, as it would be used. Patience is the only thing fitted, and it is matched to the
    first panel, so agreement there is by construction. **The other panels were not used in fitting** and are the tests.
    """),
        mo.hstack([_pair(_fitted, "Fitted", "matched by construction"),
                   _pair(_wealth, "Tested: median liquid wealth", "over the group's median disposable income"),
                   _pair(_mpc, "Tested: propensity to consume", "share of a month's income spent within a year"), _dc, _dl, _yc], wrap=True, justify="start", gap=1.5),
        mo.md(f"""
    What the model gets wrong for {NAMES[cc]} in the base model, which matters for how it should be used:

    - **The top of the wealth distribution is missing.** The richest tenth hold {1 - Y["lorenz"][90]:.0%} of liquid wealth, against
      {1 - dict(_lz)[90]:.0%} in the survey. {_edu}
    - **Spending falls too steeply with wealth.** From the second to the richest fifth the propensity to consume goes from
      {Y["mpc_quintile"][1]:.2f} to {Y["mpc_quintile"][4]:.2f}, against {_get("mpc_mean", "Q2")[0]:.2f} to {_get("mpc_mean", "Q5")[0]:.2f} in the survey. The poorest fifth spend {Y["mpc_quintile"][0]:.2f}, against
      {_get("mpc_mean", "Q1")[0]:.2f}, and all households together {_m["mpc12"]:.2f}, against {_get("mpc_mean", _nr)[0]:.2f}.

    Data: HFCS 2021, households whose reference person is not retired (wealth quintiles are of all households), bars for 95
    per cent confidence intervals. Lottery evidence: Fagereng, Holm and Natvik (2021), as read in their 2019 working paper.
    """),
        mo.md(f"""
    ### In line with other models of its kind

    Kaplan and Violante (2022) find that models with a single asset give a yearly propensity to consume of 0.59 when 14 per
    cent of households live hand to mouth and 0.77 when 37 per cent do. Mine gives {min(_mpcs):.2f} to {max(_mpcs):.2f} across the three
    countries, with {min(_htms):.0%} to {max(_htms):.0%} living hand to mouth, so its high propensities are of the kind this family
    produces. France sits inside their range, while Germany and Italy lie below it for the share living hand to mouth that they have. The
    comparison is loose, since theirs is a windfall of 500 dollars and mine is a month of the household's own income.
    Their two-asset models also hold people with a house or a pension and little cash, the wealthy hand-to-mouth of
    Kaplan, Violante and Weidner (2014), whom a single asset cannot show.
    """),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Adding each dimension

    Each economy here is fitted again after a dimension is added, so all four match the share living hand to mouth. An
    economic model with more in it still has to fit the economy, and this section asks what else moves when it does.
    """)
    return


@app.cell
def _(BLUE, NAMES, ORANGE, R, alt, cc, finish, mo, pd):
    _configs = {"G": "G_at_G", "G + S": "GS_at_GS", "G + A": "GA_at_GSA", "G + S + A": "GSA_at_GSA"}
    _m = {_n: R["main"][f"{cc}_{_k}"]["moments"] for _n, _k in _configs.items()}
    _d = pd.DataFrame(R["data"][cc])

    def _survey(moment):
        r = _d[(_d.moment == moment) & (_d.group == "not retired")].iloc[0]
        return r.value, r.se

    def _dots(key, title, sub, survey=None, names=False, fmt=".0%"):
        df = pd.DataFrame([dict(economy=n, source="model", value=m[key]) for n, m in _m.items()])
        color = alt.Color("source:N", scale=alt.Scale(domain=["model", "survey"], range=[BLUE, ORANGE]), legend=alt.Legend(symbolOpacity=1) if names else None)
        x = alt.X("value:Q", title=None, scale=alt.Scale(zero=True), axis=alt.Axis(format=fmt, tickCount=4))
        layers = []
        if survey:
            v, se = _survey(survey)
            s = alt.Chart(pd.DataFrame([dict(source="survey", value=v, lo=v - 1.96 * se, hi=v + 1.96 * se)]))
            tip = [alt.Tooltip("value:Q", format=".3f", title="survey"), alt.Tooltip("lo:Q", format=".3f", title="from"), alt.Tooltip("hi:Q", format=".3f", title="to")]
            layers += [s.mark_rect(opacity=0.18).encode(x=alt.X("lo:Q", title=None), x2="hi:Q", color=color, tooltip=tip),
                       s.mark_rule(strokeWidth=2).encode(x=x, color=color, tooltip=tip)]
        layers.append(alt.Chart(df).mark_point(size=90, filled=True, opacity=1, shape="circle").encode(
            x=x, y=alt.Y("economy:N", sort=list(_configs), title=None, axis=alt.Axis(labels=names, ticks=names)), color=color,
            tooltip=["economy:N", alt.Tooltip("value:Q", format=".3f")]))
        chart = finish(alt.layer(*layers).properties(width=108, height=162, title=alt.Title(title, subtitle=sub)))
        return mo.as_html(chart).style({"width": "185px" if names else "148px"})  # three fit side by side

    _g, _a = _m["G"], _m["G + A"]
    if cc == "FR":
        _agency = "fear enters wellbeing only and leaves choices alone, so little moves"
    else:
        _gap = [abs(_q["mpc12"] - _survey("mpc_mean")[0]) for _q in (_g, _a)]
        _way = "closer to" if _gap[1] < _gap[0] else "further from"
        _verb = lambda k: "goes up" if _a[k] > _g[k] else "goes down"
        _both = (f"both spending out of a windfall and the fall on job loss go up ({_g['mpc12']:.2f} to {_a['mpc12']:.2f} and {_g['fall_on_job_loss']:.2f} to {_a['fall_on_job_loss']:.2f})"
                 if _a["mpc12"] > _g["mpc12"] and _a["fall_on_job_loss"] > _g["fall_on_job_loss"] else
                 f"spending out of a windfall {_verb('mpc12')} ({_g['mpc12']:.2f} to {_a['mpc12']:.2f}) and the fall on job loss {_verb('fall_on_job_loss')} ({_g['fall_on_job_loss']:.2f} to {_a['fall_on_job_loss']:.2f})")
        _agency = (f"fear of losing the job makes households save more, so a match to the same share living hand to mouth needs less patience, "
                   f"and {_both}. In {NAMES[cc]} the propensity moves {_way} the survey")
    mo.vstack([
        mo.hstack([_dots("hand_to_mouth", ["Living hand", "to mouth"], ["matched by", "construction"], "htm_model_narrow_total", names=True),
                   _dots("mpc12", ["Propensity", "to consume"], ["tested, over", "twelve months"], "mpc_mean"),
                   _dots("fall_on_job_loss", ["Fall in spending", "on losing a job"], ["first twenty weeks,", "tested in section 6"])],
                  wrap=True, justify="start", gap=1),
        mo.md(f"""
    | Dimension | What it explains | What it does to the economic fit in {NAMES[cc]} |
    |:---|:---|:---|
    | **S** | Who takes part in community life, and how that depends on others | Nothing moves |
    | **A** | What insecurity costs, how hard people look for work, and how they respond to benefits | {_agency[0].upper() + _agency[1:]} |
    | **E** | Differences between cities, towns and rural areas | Solved at the national parameters, the national share living hand to mouth stays within 0.006 of its target |
    """),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. What each dimension does

    Choose a country and switch the dimensions on. Agency is on to begin with. Every parameter is held at its value in the
    full model, so a switch shows what a dimension does and nothing else. This differs from section 3, where each economy was fitted
    again. Solid lines are the economy you have chosen, and dashed lines the same economy with gain alone. When a switch leaves a curve where it was, the two lie on top of each
    other, which is itself a result: that dimension does not work through that choice.
    """)
    return


@app.cell
def _(controls):
    controls
    return


@app.cell
def _(mo):
    mo.md(r"""
    **What each switch does.**

    - **S, solidarity,** changes who takes part in community life, and little else. Taking part draws on time and on
      whether others take part, so S neither deepens a shock to jobs nor softens it.
    - **A, agency,** changes the most: how much households save, how hard they look for work, and what insecurity costs
      them.
    - **E, environment,** adds charts by type of place further down and leaves the curves as they are. Each type of place is
      solved as an economy of its own, and together they leave the national share living hand to mouth within 0.006 of its
      target.
    """)
    return


@app.cell
def _(NAMES, R, cc, mo, on_A, on_S, status):
    cfg = "G" + ("S" if on_S.value else "") + ("A" if on_A.value else "")
    X = R["main"].get(f"{cc}_{cfg}_at_GSA")
    X0 = R["main"].get(f"{cc}_G_at_GSA")
    mo.stop(X is None or X0 is None, mo.callout(mo.md(f"The results for {NAMES[cc]} with {cfg} are not in the results file yet."), kind="warn"))
    st = status.value
    label_on = " + ".join(cfg)
    return X, X0, cfg, label_on, st


@app.cell
def _(X, X0, cc, curves, mo, on_A, on_S, st):
    _who = ["households in work", "households out of work and looking"][st]
    _row = [
        curves(X, X0, "c", st, "Consumption", _who, "share of mean income"),
        curves(X, X0, "save", st, "Saving", _who + ", change in wealth over the quarter", "share of mean income"),
    ]
    if on_A.value:
        _row.append(curves(X, X0, "find_work", 1, "Chance of finding work", "households out of work, over a quarter", "chance", ".0%"))
    if on_S.value:
        _row.append(curves(X, X0, "take_part", 0, "Chance of taking part", "households in work", "chance", ".0%", show_old=False))
    mo.vstack([
        mo.md("""
    ### What households choose

    Consumption rises with wealth and bends most near zero, where households cannot smooth a bad quarter. Those with
    little wealth in work build a buffer, and those with a lot run it down, so each group is pulled towards a buffer of
    its own. Out of work, households live off what they saved.
    """ + ("""
    With A on in France, the fear of losing one's job lowers wellbeing and leaves saving alone. Letting it drive saving, as
    in Germany and Italy, would need a discount factor of about 0.70 a year to match how many live hand to mouth.
    """ if on_A.value and cc == "FR" else "")),
        mo.hstack(_row, wrap=True, justify="start", gap=1.5),
    ])
    return


@app.cell
def _(AQUA, H, R, W, X, X0, alt, cc, cfg, curves, finish, mo, on_A, on_S, pd, st):
    _who = ["households in work", "households out of work and looking"][st]
    _row = [
        curves(X, X0, "mpc12", st, "Marginal propensity to consume", _who + ", over twelve months", "share of a windfall spent", ".0%"),
        curves(X, X0, "mps_q", st, "Marginal propensity to save", _who + ", within the quarter", "share of a windfall kept", ".0%"),
    ]
    _wf = pd.DataFrame(dict(quarter=range(1, len(X["windfall"]) + 1), share=X["windfall"]))
    _row.append(finish(alt.Chart(_wf).mark_bar(color=AQUA, cornerRadiusEnd=3, size=10).encode(
        x=alt.X("quarter:Q", title="quarters since the windfall", scale=alt.Scale(domain=[0, len(_wf) + 1])),
        y=alt.Y("share:Q", title="share spent in the quarter", axis=alt.Axis(format=".0%", tickCount=5)),
        tooltip=["quarter:Q", alt.Tooltip("share:Q", format=".1%")]).properties(
        width=W, height=H, title=alt.Title("Spending of a windfall over time", subtitle="all households, one month of their own income"))))
    _t = R["time"].get(f"{cc}_{cfg}_at_GSA")
    if on_S.value:
        _row.append(curves(X, X0, "take_part_windfall", 0, "Propensity to take part, from money", "households in work, after one month's income",
                           "change in the chance, points", ".2f", scale=100, show_old=False))
        if _t:
            _tt = pd.DataFrame(dict(use=["leisure", "work", "taking part"], share=[_t["leisure"], _t["work"], _t["taking_part"]]))
            _b = alt.Chart(_tt).encode(y=alt.Y("use:N", sort=None, title=None), x=alt.X("share:Q", title="share of the hour", axis=alt.Axis(format=".0%")))
            _row.append(finish((_b.mark_bar(color=AQUA, cornerRadiusEnd=3, size=22) + _b.mark_text(align="left", dx=5, color="#444444").encode(
                text=alt.Text("share:Q", format=".1%"))).properties(
                width=W, height=H, title=alt.Title("Propensity to take part, from time", subtitle="where an hour a week of free time goes, in work"))))
    _s = """
    With S on, the same question is asked of community life. The propensity to take part is the counterpart of a marginal
    propensity to contribute to a public good: how much more likely a household is to take part when it is given money, and
    how much of an hour of free time goes there. """ + ("""With A on as well, some households choose their hours, and money
    lets them work less and take part more.
    """ if on_A.value else """With S alone, money does nothing for taking part, since the job sets the hours and what is scarce
    is time. Switch A on and some households choose their hours, so that money buys time.
    """) if on_S.value else ""
    mo.vstack([
        mo.md("""
    ### Marginal propensities

    What households do with a windfall, by how much wealth they hold. Open this for the charts.
    """),
        mo.accordion({"Show the charts": mo.vstack([mo.md(f"""
    Within a year, households near zero wealth spend most of a windfall of one month's own income, and those with about a
    year of income saved keep most of it. The two shares within a quarter sum to one, except where the windfall reduces a means-tested benefit
    or, with A on, lets a household work less.
    {_s}"""),
            mo.hstack(_row, wrap=True, justify="start", gap=1.5),
        ])}),
    ])
    return


@app.cell
def _(BLUE, GREY, H, ORANGE, R, W, X, X0, alt, cc, cfg, finish, label_on, mo, on_A, on_E, on_S, pd):
    _base = "GA" if on_A.value else "G"
    _rows = []
    for _k, _n in ((_base, "G + A" if _base == "GA" else "G alone"),) + ((("G", "G alone"),) if _base == "GA" else ()):
        _d = R["supply"].get(f"{cc}_{_k}_at_GSA")
        for _r in sorted(_d["rows"]) if _d else []:
            for _j, _e in ((2, "below tertiary"), (3, "tertiary")):
                _rows.append(dict(rate=_r[0], wealth=_r[_j], education=_e, economy=_n))
    _charts, _supply = [], None
    if _rows:
        _df = pd.DataFrame(_rows); _names = list(dict.fromkeys(_df.economy))
        _c = alt.Chart(_df).encode(
            x=alt.X("wealth:Q", title="mean liquid wealth, years of mean income"),
            y=alt.Y("rate:Q", title="real return, a year", axis=alt.Axis(format=".0%", tickCount=6)),
            color=alt.Color("education:N", scale=alt.Scale(domain=["below tertiary", "tertiary"], range=[BLUE, ORANGE])),
            strokeDash=alt.StrokeDash("economy:N", scale=alt.Scale(domain=_names, range=[[1, 0], [5, 4]][: len(_names)]), legend=alt.Legend() if len(_names) > 1 else None),
            order="rate:Q", tooltip=["economy:N", "education:N", alt.Tooltip("rate:Q", format=".1%"), alt.Tooltip("wealth:Q", format=".2f")])
        _supply = finish((_c.mark_line(strokeWidth=2) + _c.mark_point(size=60, filled=True).encode(strokeDash=alt.value([1, 0]))).properties(
            width=W, height=H, title=alt.Title("Asset supply", subtitle="savings rise with the return, by education")))

    _bins = ["0 to 1%", "1 to 2%", "2 to 4%", "4 to 8%", "1 to 1.5 months", "1.5 to 3 months", "3 to 6 months", "6 to 9 months", "9 to 12 months", "1 to 1.5 years", "1.5 to 2 years", "over 2 years"]
    _h = pd.concat([pd.DataFrame(dict(wealth=_bins, share=X[_k]["share"], education=_e)) for _k, _e in (("hist_low", "below tertiary"), ("hist_high", "tertiary"))])
    _charts.append(finish(alt.Chart(_h).mark_bar(cornerRadiusEnd=2).encode(
        x=alt.X("wealth:N", sort=_bins, title="liquid wealth in mean income", axis=alt.Axis(labelAngle=-45)), xOffset=alt.XOffset("education:N"),
        y=alt.Y("share:Q", title="share of the group", axis=alt.Axis(format=".0%", tickCount=5)),
        color=alt.Color("education:N", scale=alt.Scale(domain=["below tertiary", "tertiary"], range=[BLUE, ORANGE])),
        tooltip=["education:N", "wealth:N", alt.Tooltip("share:Q", format=".1%")]).properties(width=W, height=H,
        title=alt.Title("Who holds what", subtitle="households by liquid wealth"))))

    _l = pd.concat([pd.DataFrame(dict(people=[i / 100 for i in range(101)], share=_d["lorenz"], economy=_n))
                    for _d, _n in ([(X, label_on)] + ([(X0, "G alone")] if cfg != "G" else []))])
    _eq = alt.Chart(pd.DataFrame(dict(people=[0, 1], share=[0, 1]))).mark_line(color=GREY, strokeWidth=1).encode(x="people:Q", y="share:Q")
    _lc = alt.Chart(_l).mark_line(strokeWidth=2, color=BLUE).encode(
        x=alt.X("people:Q", title="households, poorest to richest", axis=alt.Axis(format=".0%")), y=alt.Y("share:Q", title="share of liquid wealth", axis=alt.Axis(format=".0%")),
        strokeDash=alt.StrokeDash("economy:N", scale=alt.Scale(domain=[label_on, "G alone"], range=[[1, 0], [5, 4]]), legend=alt.Legend() if cfg != "G" else None),
        tooltip=["economy:N", alt.Tooltip("people:Q", format=".0%"), alt.Tooltip("share:Q", format=".1%")])
    _charts.append(finish((_eq + _lc).properties(width=W, height=H, title=alt.Title("Concentration of liquid wealth", subtitle="Lorenz curve, grey line for equal shares"))))

    _place = []
    if on_E.value:
        _pc = {"G": "GE", "GS": "GSE", "GA": "GSAE", "GSA": "GSAE"}[cfg]
        _p = pd.DataFrame(R["places"][_pc]); _p = _p[(_p.country == cc) & _p.place.isin(["cities", "towns_and_suburbs", "rural"])]
        _lab = {"hand_to_mouth": "Living hand to mouth", "share_out_of_work": "Out of work, looking or inactive", "participation": "Taking part"}
        for _m, _t in _lab.items():
            if _m == "participation" and not on_S.value:  # taking part is a choice only with S on
                continue
            _q = _p[_p.measure == _m].assign(place=lambda d: d.place.str.replace("_", " "))
            if len(_q):
                _b = alt.Chart(_q).encode(y=alt.Y("place:N", sort=["cities", "towns and suburbs", "rural"], title=None),
                                          x=alt.X("value:Q", title=None, axis=alt.Axis(format=".0%", tickCount=5)))
                _place.append(finish((_b.mark_bar(color=BLUE, cornerRadiusEnd=3, size=22) + _b.mark_text(align="left", dx=5, color="#444444").encode(
                    text=alt.Text("value:Q", format=".1%"))).properties(width=W, height=110, title=alt.Title(_t, subtitle="by type of place"))))
    _note = " Places were solved with S and A together, so the figures by place are those of the full model." if on_E.value and cfg == "GA" else ""
    _out = [
        mo.md("""
    ### Wealth, across households and in the aggregate
    """),
        mo.hstack(_charts, wrap=True, justify="start", gap=1.5),
    ]
    if _supply is not None:
        _out.append(mo.accordion({"Asset supply: how saving responds to the return": mo.vstack([mo.md("""
    Households save more when saving pays more, so the economy's supply of assets slopes up. Those with tertiary education
    are more patient and save more at every return. S is left out of the asset supply curve, which it barely moves.
    """), _supply])}))
    if _place:
        _out += [mo.md("**With E on**, each country is made of cities, towns and suburbs, and rural areas, which differ in their labour markets." + _note),
                 mo.hstack(_place, wrap=True, justify="start", gap=1.5)]
    mo.vstack(_out)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Shocks and policy

    Each shock below happens once, in the quarter marked zero, and nobody saw it coming. Nothing lasting changes, so
    households go on choosing as before from their new position, and the economy returns to where it started. Interest
    rates, wages, taxes and other people's participation are held fixed, and the cost of a transfer is not charged to anyone.
    """)
    return


@app.cell
def _(mo):
    shock = mo.ui.dropdown({"One in a hundred workers loses the job": "job_losses", "One month of mean income to every household": "cash_all",
                            "The same transfer, only to those out of work and looking": "cash_unemployed"},
                           value="One in a hundred workers loses the job", label="Shock")
    shock
    return (shock,)


@app.cell
def _(BLUE, GREY, H, W, X, X0, alt, cfg, finish, label_on, mo, on_S, pd, shock):
    _cols = X["path_columns"]

    def _dev(d, name, rel):
        j = d["path_columns"].index(name); p, b = d[shock.value][j], d["base"][j]
        return [100 * (x / y - 1) if rel else 100 * (x - y) for x, y in zip(p, b)]

    def _path(name, title, unit, rel=False, old=True):
        rows = []
        for n, d in [(label_on, X)] + ([("G alone", X0)] if cfg != "G" and old else []):
            rows += [dict(quarter=t, value=v, economy=n) for t, v in enumerate(_dev(d, name, rel))]
        df = pd.DataFrame(rows)
        zero = alt.Chart(pd.DataFrame(dict(v=[0]))).mark_rule(color=GREY, strokeWidth=1).encode(y="v:Q")
        c = alt.Chart(df).encode(x=alt.X("quarter:Q", title="quarters after the shock", axis=alt.Axis(tickCount=6)), y=alt.Y("value:Q", title=unit, axis=alt.Axis(tickCount=5)),
                                 strokeDash=alt.StrokeDash("economy:N", scale=alt.Scale(domain=[label_on, "G alone"], range=[[1, 0], [5, 4]]), legend=alt.Legend(symbolType="stroke") if cfg != "G" and old else None),
                                 tooltip=["economy:N", "quarter:Q", alt.Tooltip("value:Q", format=".3f", title=unit)])
        return finish((zero + c.mark_line(strokeWidth=2, color=BLUE) + c.mark_point(size=80, opacity=0)).properties(width=W, height=H, title=title))

    _r = [_path("consumption", "Consumption per head", "per cent", rel=True), _path("looking", "Out of work and looking", "percentage points"),
          _path("hand_to_mouth", "Living hand to mouth", "percentage points"), _path("wealth", "Liquid wealth per head", "per cent", rel=True)]
    if on_S.value:
        _r.append(_path("taking_part", "Taking part", "percentage points", old=False))
    mo.vstack([mo.hstack(_r, wrap=True, justify="start", gap=1.5),
               mo.md("""
    With A on, people out of work choose how hard to look, so a transfer to them slows their return to work a little, which
    gain alone cannot show. Living hand to mouth means holding less than a week of one's own income. The share can dip when jobs are
    lost, because the same savings then cover more weeks of a smaller income.
    Wealth can recover in part, or even overshoot, before insurance benefits run out, as those still out of work save ahead of it.
    """)])
    return


@app.cell
def _(BLUE, GREY, NAMES, ORANGE, R, alt, cc, finish, mo, pd):
    _s = pd.DataFrame(R["scenarios"]); _s = _s[_s.country == cc]
    _d = pd.DataFrame(R["dread_sizes"]); _d = _d[_d.country == cc]
    _up = "unemployment benefits up 10 per cent"
    _b = _d[_d.scenario == _up]; _fin = -float(_s[(_s.scenario == _up) & (_s.term == "financing the benefits")].value.iloc[0])
    _full, _small = float(_b.full.sum()), float(_b.small.sum())
    _verdict = (f"At the smaller size the gain from lower dread is below the cost of financing in {NAMES[cc]}, so the sign of the total depends on a fall in consumption that the model gets wrong."
                if _small < _fin else
                f"The gain from lower dread is above the cost of financing in {NAMES[cc]} at both sizes, although the total still rests on a fall in consumption that the model gets wrong.")
    _out = []
    for _n in _s.scenario.unique():
        _q = _s[_s.scenario == _n].assign(kind=lambda d: d.term.map(lambda t: "material" if ("consumption" in t or "financing" in t) else "beyond income"))
        _c = alt.Chart(_q).encode(y=alt.Y("term:N", sort=list(_q.term), title=None, axis=alt.Axis(labelLimit=200)),
                                  x=alt.X("value:Q", title="points of life satisfaction per head and year", scale=alt.Scale(domain=[-0.025, 0.01]), axis=alt.Axis(tickCount=5)))
        _z = alt.Chart(pd.DataFrame(dict(v=[0]))).mark_rule(color=GREY, strokeWidth=1).encode(x="v:Q")
        _out.append(finish((_c.mark_bar(size=18, cornerRadiusEnd=3).encode(color=alt.Color("kind:N", scale=alt.Scale(domain=["material", "beyond income"], range=[BLUE, ORANGE])),
                                                                   tooltip=["term:N", alt.Tooltip("value:Q", format="+.3f")]) + _z
                            + alt.Chart(_d[_d.scenario == _n]).mark_tick(thickness=3, size=24, color="#333333").encode(
                                y=alt.Y("term:N", sort=list(_q.term)), x="small:Q",
                                tooltip=["term:N", alt.Tooltip("small:Q", format="+.4f", title="at the smaller size")])).properties(
            width=300, height=170, title=_n[0].upper() + _n[1:])))
    mo.vstack([
        mo.md(f"""
    ### Lasting changes, and what they cost beyond income

    For a change that lasts, I compare the economy before and after it has settled, with gain and agency on. The bars count
    each effect in points of life satisfaction (0 to 10) for {NAMES[cc]}. A model of consumption alone would see only the
    blue bars. The first chart is the result at the top of the page, term by term.

    Dread is shown at two sizes. The bar takes the model's own fall in consumption on losing a job, which is too large. The
    dark mark shrinks that fall to the one measured in French bank accounts (section 6), with households' choices held. Germany and Italy borrow the French figure.
    """),
        mo.hstack(_out, wrap=True, justify="start", gap=1.5),
        mo.md(f"""
    **This page does not say whether benefits should rise.** For {NAMES[cc]}, the gain from lower dread when benefits go up is
    {_full:.3f} points at the full size and {_small:.3f} at the smaller one, against {_fin:.3f} for paying for them. {_verdict}
    Neither size is a bound.

    The cost of greater job insecurity is the safer result, since most of it does not rest on dread. In both charts wages and
    the interest rate do not respond, and the model probably makes insurance look more valuable than it is.

    S and E are left out of these charts. With S on as well, which I ran for Germany, every result moves by at most 6 per
    cent. With E on, greater job insecurity costs about the same per head in every type of place in France and Italy, while
    German cities lose about twice as much as rural areas in consumption and in the gap of those out of work.
    """),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6. How far to trust it
    """)
    return


@app.cell
def _(AQUA, BLUE, GREY, NAMES, ORANGE, R, alt, finish, mo, pd):
    _k = pd.DataFrame(R["checks"])

    def _cash(c, config):
        return float(_k[(_k.kind == "cash") & (_k.country == c) & (_k.config == config) & (_k.measure == "mpc12")].value.iloc[0])

    _narrow = {c: R["main"][f"{c}_G_at_G"]["moments"]["mpc12"] for c in NAMES}
    _broad = {c: _cash(c, "G") for c in NAMES}
    _surv, _rows = {}, []
    _labels = ["model, narrow cash", "model, saving accounts counted", "survey"]
    for c, n in NAMES.items():
        _d = pd.DataFrame(R["data"][c])
        r = _d[(_d.moment == "mpc_mean") & (_d.group == "not retired")].iloc[0]
        _surv[c] = r.value
        _rows += [dict(country=n, source=_labels[0], value=_narrow[c], lo=_narrow[c], hi=_narrow[c]),
                  dict(country=n, source=_labels[1], value=_broad[c], lo=_broad[c], hi=_broad[c]),
                  dict(country=n, source=_labels[2], value=r.value, lo=r.value - 1.96 * r.se, hi=r.value + 1.96 * r.se)]
    _df = pd.DataFrame(_rows)
    _base = alt.Chart(_df).encode(y=alt.Y("country:N", sort=["France", "Germany", "Italy"], title=None),
                                  color=alt.Color("source:N", scale=alt.Scale(domain=_labels, range=[BLUE, AQUA, ORANGE])))
    _line = alt.Chart(_df[_df.source != "survey"]).mark_line(color=GREY, strokeWidth=2).encode(
        y=alt.Y("country:N", sort=["France", "Germany", "Italy"]), x="value:Q", detail="country:N")
    _ci = _base.transform_filter("datum.source == 'survey'").mark_rule(strokeWidth=2).encode(
        x=alt.X("lo:Q", title="share of a month's income spent within a year", axis=alt.Axis(format=".0%", tickCount=5)), x2="hi:Q")
    _pt = _base.mark_point(size=90, filled=True, opacity=1).encode(
        x=alt.X("value:Q", scale=alt.Scale(zero=True)), shape=alt.Shape("source:N", scale=alt.Scale(domain=_labels, range=["circle", "circle", "diamond"])),
        tooltip=["country:N", "source:N", alt.Tooltip("value:Q", format=".3f")])
    _chart = finish((_line + _ci + _pt).properties(width="container", height=150, title=alt.Title("Propensity to consume, two definitions of cash", subtitle="gain alone, over twelve months")))
    mo.vstack([
        mo.md("""
    ### Spending out of a windfall
    """),
        mo.as_html(_chart).style({"width": "100%", "max-width": "640px"}),
        mo.md(f"""
    How much of this miss is the model's own depends on what counts as cash. The calibration follows Kaplan, Violante
    and Weidner (2014) and leaves saving accounts out. In France these include the Livret A, which can be drawn on at once.
    When I count them and fit again, the French propensity goes from {_narrow["FR"]:.2f} to {_broad["FR"]:.2f}, against {_surv["FR"]:.2f} in the survey, so about two thirds of the
    French miss comes from the definition and a third is the model's own. The German one goes from {_narrow["DE"]:.2f} to {_broad["DE"]:.2f}, against {_surv["DE"]:.2f}, and
    the Italian from {_narrow["IT"]:.2f} to {_broad["IT"]:.2f}, against {_surv["IT"]:.2f}, so the wider definition takes both of them below the survey. With agency on it gives {_cash("DE", "GA"):.2f} in Germany and {_cash("IT", "GA"):.2f} in Italy,
    within about 0.05 of the survey in both. I show both definitions as a range and keep the narrow one, since choosing the definition country by country
    would be fitting by hand. The wider definition has a cost of its own, because in France and Germany the median household then holds about half the
    cash it does in the survey.

    I also tested whether two groups with different patience would do better. The French propensity then falls
    to 0.60 at best, and no mix in France or Italy also gives the right median wealth, so I keep a single patience for each level of education.
    """),
    ])
    return


@app.cell
def _(BLUE, H, ORANGE, R, W, alt, finish, mo, pd):
    _k = pd.DataFrame(R["checks"])

    def _v(kind, c, variant, measure):
        q = _k[(_k.kind == kind) & (_k.country == c) & (_k.variant == variant) & (_k.measure == measure)]
        if kind == "loss":
            q = q[q.config == "GA"]
        return float(q.value.iloc[0])

    _windows = {"first_quarter": "months 0 to 2", "second_quarter": "months 3 to 5", "six_months": "over six months"}
    _df = pd.DataFrame([dict(window=n, source=s, value=_v(kind, "FR", w, "spending_fall"))
                        for w, n in _windows.items() for s, kind in (("model", "loss"), ("study", "study"))])
    _chart = finish(alt.Chart(_df).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("window:N", sort=list(_windows.values()), title=None, axis=alt.Axis(labelAngle=0)), xOffset=alt.XOffset("source:N", sort=["model", "study"]),
        y=alt.Y("value:Q", title="fall in spending", axis=alt.Axis(format=".0%", tickCount=5)),
        color=alt.Color("source:N", scale=alt.Scale(domain=["model", "study"], range=[BLUE, ORANGE])),
        tooltip=["source:N", "window:N", alt.Tooltip("value:Q", format=".1%")]).properties(
        width=W * 1.5, height=H, title=alt.Title("Spending after losing a job, France", subtitle="against the last quarter in work")))
    _m, _s = _v("loss", "FR", "six_months", "spending_fall"), _v("study", "FR", "six_months", "spending_fall")
    mo.vstack([
        mo.md("""
    ### The fall in spending on losing a job
    """),
        _chart,
        mo.md(f"""
    The best like-for-like evidence is French. Bonnet and co-authors (2024)
    follow bank accounts of households out of work for at least six months, and find that spending falls by {_s:.0%} over
    those months. Measured the same way the model gives {_m:.0%} for France, about one and a half times as much, most of
    the gap coming in the first three months. In the data, a final settlement and slow adjustment hold spending up at first. Income also falls by less in the model, {_v("loss", "FR", "six_months", "income_fall"):.0%} against {_v("study", "FR", "six_months", "income_fall"):.0%}, so for
    each euro of income lost the model's households cut spending about twice as much, {_v("loss", "FR", "six_months", "pass_through"):.2f} against {_v("study", "FR", "six_months", "pass_through"):.2f}. I have no such
    study for Germany or Italy, where the model gives {_v("loss", "DE", "six_months", "spending_fall"):.0%} and {_v("loss", "IT", "six_months", "spending_fall"):.0%}. Swedish evidence ranges from 4 per cent over the
    first twenty weeks (Kolsrud and co-authors 2018) to 13 per cent (Landais and Spinnewijn 2021). The model therefore overstates what benefits
    are worth as insurance.

    The French study also finds that households with little cash cut spending more for each euro lost. The model gives no
    clear answer here, since its pattern reverses with the moment at which cash is measured, the start or the end of the last
    quarter in work. I draw no conclusion from it.
    """),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### What is left out

    The top of the wealth distribution is missing from the model, as the comparison with the survey in section 2 shows.

    Total wealth is outside the model. It has liquid wealth only, so its distribution should not be compared with net wealth,
    most of which is housing.

    Wages and the interest rate are fixed, so no result here includes how prices would respond to a shock or a policy.

    The survey gap for people out of work compares different people at one time, so part of it may reflect who becomes
    unemployed.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Sources and use

    The code, the model note with every limit and its evidence, and all tables are at
    [github.com/conway1521/sage_macro](https://github.com/conway1521/sage_macro), under the MIT licence. This page shows
    saved results: the model itself is written in Julia and takes from minutes to hours to solve.

    This page uses data from the Eurosystem Household Finance and Consumption Survey. Results are aggregates, and cells with
    fewer than 30 households are suppressed. The life satisfaction gap uses the European Social Survey, rounds 6, 7, 10
    and 11.

    - Aiyagari, S. R. (1994). Uninsured idiosyncratic risk and aggregate saving. *Quarterly Journal of Economics* 109(3).
    - Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment:
      evidence from French bank account data. *INSEE Documents de travail* 2024-23.
    - Conway, A. (2020). Wellbeing and macroeconomics: a SAGE approach. Master's thesis, Sciences Po.
    - Fagereng, A., Holm, M. B. and Natvik, G. J. (2021). MPC heterogeneity and household balance sheets. *American Economic
      Journal: Macroeconomics* 13(4).
    - HM Treasury (2021). *Wellbeing guidance for appraisal: supplementary Green Book guidance*. London.
    - Huggett, M. (1993). The risk-free rate in heterogeneous-agent incomplete-insurance economies. *Journal of Economic
      Dynamics and Control* 17(5-6).
    - Kaplan, G. and Violante, G. L. (2022). The marginal propensity to consume in heterogeneous agent models. *Annual
      Review of Economics* 14.
    - Kaplan, G., Violante, G. L. and Weidner, J. (2014). The wealthy hand-to-mouth. *Brookings Papers on Economic Activity*
      2014(1).
    - Kolsrud, J., Landais, C., Nilsson, P. and Spinnewijn, J. (2018). The optimal timing of unemployment benefits: theory and
      evidence from Sweden. *American Economic Review* 108(4-5).
    - Landais, C. and Spinnewijn, J. (2021). The value of unemployment insurance. *Review of Economic Studies* 88(6).
    - Lima de Miranda, K. and Snower, D. J. (2020). Recoupling economic and social prosperity. *Global Perspectives* 1(1).
    """)
    return


if __name__ == "__main__":
    app.run()
