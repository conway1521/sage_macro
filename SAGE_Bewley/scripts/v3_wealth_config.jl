# The single asset as all net wealth (v3_net_wealth.jl): a longer grid and, for `wealth`, the return on housing.
# SAGE_V3_WEALTH = "deposit|wealth,TOP,POINTS", with TOP in quarterly units.
function v3_wealth_config(c)
    ret, top, n = split(ENV["SAGE_V3_WEALTH"], ",")
    R = manual_input(c.country, "r_deposits_real") + (ret == "wealth" ? manual_input(c.country, "illiquid_premium") : 0.0)
    SAGEConfig(c; a_max = parse(Float64, top), na = parse(Int, n), R_one = R^(1 / c.period))
end
