def test_hess_3source_energy_balance_and_adaptive_ems():
    prof = build_profile(P, Scenario(t_cruise=600.0, h_cruise=400.0, u20=10.0))
    fade = FadeScenario(start_frac=0.1, fc_health_drop=0.10, bat_r_mult_extra=1.0, sc_r_mult_extra=0.3)

    out_rb, s_rb = run_mission(System(P), prof, ems.RuleBasedHESS(), fade=fade)
    out_ad, s_ad = run_mission(System(P), prof, ems.AdaptiveHealthEMS(), fade=fade)
    out_ob, s_ob = run_mission(System(P), prof, ems.AdaptiveHealthEMS(use_observer=True), fade=fade)

    for out in (out_rb, out_ad, out_ob):
        assert np.allclose(out["P_load"], P.fc.eta_dc * out["P_fc"] + out["P_bat"] + out["P_sc"], atol=1e-4)

    # Bộ thích nghi phải giảm dòng đỉnh pin hoặc giữ dòng đỉnh thấp hơn đáng kể khi pin yếu/nóng
    assert s_ad["I_bat_peak_C"] <= s_rb["I_bat_peak_C"]
    assert s_ob["H2_g"] > 0 and s_ad["SOC_min"] >= 0.25
