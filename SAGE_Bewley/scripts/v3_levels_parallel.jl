# The hours a job asks (job_effort_levels, sage_modular.jl), the same household problems in the same order, sent to the
# workers instead of solved one after another: on a grid of 500 points they took three to five and a half hours of a run.
# Read only by version 3's scripts, after modular_workers.jl. The levels are printed, so a run cut short can be resumed.
function job_effort_levels(c::SAGEConfig)
    c0 = SAGEConfig(c; S = false, effort_mode = :job, effort_by_cell = (Float64[], Float64[]), control_share = (0.0, 0.0))
    cs = cells_of(c0); _, bw = betas_of(c0); cT = SAGEConfig(c0; lumptax = c0.lumptax + ui_tax_of(c0))
    js = [(g, k, p) for g in 1:2 for (k, p) in enumerate(params_of(cT, cs[g]))]; θ = c0.theta
    t = @elapsed out = pmap(js) do (g, k, p)
        s = solve_participation_logit(update(p; social_strength = 0.0), 1.0; theta = θ, full = true)
        (e = s.effort_set, gap = s.effort_gap)
    end
    lv = Tuple(sum(bw[k] .* out[n].e for (n, (h, k, _)) in enumerate(js) if h == g) for g in 1:2)
    println("LEVELS after ", round(t / 60, digits = 1), " min, largest gap ", maximum(o.gap for o in out)); flush(stdout)
    lv
end
