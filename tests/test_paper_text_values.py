"""In-text numbers of the accepted manuscript against the code and the aggregate outputs.

tests/test_manuscript_tables.py covers every cell of Tables I to III and
tests/test_eegnet_and_deap_outputs.py covers Sec. V-C (EEGNet) and Sec. V-D
(DEAP). This file covers the numbers printed in running text elsewhere: the
abstract, Methods (Sec. III-B, III-E) and Results (Sec. V-A, V-B). It also checks
that the LIF update printed as Eqs. (2) and (3) gives the same spikes as the
implemented update.

Read-only: nothing here writes the manuscript, the outputs, or any figure. The
equation check runs on synthetic drives and says nothing about EEG.
"""
from __future__ import annotations

import numpy as np
import pytest

import core

CHANCE = 1.0 / 3.0


def _f(v: float, nd: int = 3) -> str:
    return f"{v:.{nd}f}"


def _s(v: float, nd: int = 3) -> str:
    """Signed, as the manuscript prints contrasts and interval bounds."""
    return f"{v:+.{nd}f}"


@pytest.fixture(scope="module")
def e1(aggregate):
    return aggregate("e1_rho_sweep.json")


@pytest.fixture(scope="module")
def e2(aggregate):
    return aggregate("e2_trainonly_pca_fills.json")


@pytest.fixture(scope="module")
def e5(aggregate):
    return aggregate("e5_controls.json")


# --- Eqs. (2) and (3) against core.lif_step ---------------------------------

def _paper_form_spikes(drive: np.ndarray, W_in: np.ndarray, W: np.ndarray) -> np.ndarray:
    """v_t = [(1-beta)(1-z_{t-1}) v_{t-1} + W z_{t-1} + W_in x_t]_+ ;  z_t = 1[v_t >= theta]."""
    T, C = drive.shape
    v = np.zeros((core.N_RES, C)); z = np.zeros((core.N_RES, C))
    out = np.zeros((T, core.N_RES, C), dtype=np.int8)
    for t in range(T):
        v = np.maximum((1.0 - core.BETA) * (1.0 - z) * v + W @ z + W_in * drive[t][None, :], 0.0)
        z = (v >= core.THETA).astype(np.float64)
        out[t] = z
    return out


def _implemented_spikes(drive: np.ndarray, W_in: np.ndarray, W: np.ndarray) -> np.ndarray:
    T, C = drive.shape
    mem = np.zeros((core.N_RES, C)); spk = np.zeros((core.N_RES, C))
    out = np.zeros((T, core.N_RES, C), dtype=np.int8)
    for t in range(T):
        mem, spk = core.lif_step(mem, spk, W_in * drive[t][None, :], W)
        out[t] = spk
    return out


@pytest.mark.parametrize("rho", [0.0, 0.9, 1.5])
def test_printed_lif_equations_give_the_implemented_spikes(synth, rho):
    """The code also subtracts theta from a spiking unit's membrane; the paper does not.

    That stored value is multiplied by (1 - z) = 0 at the next step, so the spike
    trains must agree. This pins that the printed equations describe the code.
    """
    X, _, _ = synth
    drive = np.transpose(X[:4], (1, 0, 2)).reshape(X.shape[1], -1)      # 4 observations x 34 channels
    W_in, W = core.init_weights(rho)
    paper = _paper_form_spikes(drive, W_in[:, 0][:, None], W)
    code = _implemented_spikes(drive, W_in[:, 0][:, None], W)
    assert paper.any()
    assert np.array_equal(paper, code)


# --- Sec. III-B: branching count -------------------------------------------

def test_kappa_bar_and_required_p_theta(manuscript_tex):
    """kappa-bar = mean column l1 norm of W at unit spectral radius, seed-42 weights."""
    _, W = core.init_weights(1.0)
    kappa = float(np.abs(W).sum(axis=0).mean())
    assert f"(${_f(kappa, 1)}$ for the seed-$42$ weights)" in manuscript_tex
    # "equating rho_c with rho* ~ 0.82 would require p_theta ~ 0.09"
    assert _f(1.0 / (0.82 * kappa), 2) == "0.09"
    assert "would require $p_\\vartheta\\approx0.09$" in manuscript_tex


# --- Sec. III-E: Proposition 1 and 2 numbers --------------------------------

def test_centeredness_values(e5, manuscript_tex):
    c = e5["centeredness_mean_abs_mu_over_sigma"]
    assert (f"is ${_f(c['Reservoir']['mean'], 2)}$ for the reservoir's PCA code, against "
            f"${_f(c['ERP-window']['mean'], 2)}$ for ERP-window and "
            f"${_f(c['Band-power']['mean'], 2)}$ for band-power") in manuscript_tex


def test_proposition2_floor_and_multiplier(e5, manuscript_tex):
    res = e5["clean_metrics"]["Reservoir"]["BA"]; erp = e5["clean_metrics"]["ERP-window"]["BA"]
    sent = (f"For the reservoir ($\\mathrm{{BA}}_{{\\mathrm{{clean}}}}={_f(res)}$) the floor is "
            f"${_f(CHANCE / res, 2)}$ and the error multiplier ${_f(1 / (res - CHANCE), 1)}$, against "
            f"${_f(CHANCE / erp, 2)}$ and ${_f(1 / (erp - CHANCE), 1)}$ for ERP-window (${_f(erp)}$)")
    assert sent in manuscript_tex


# --- Abstract and Sec. V-A: spectral-radius sweep (E1) ----------------------

def test_rho_contrasts(e1, manuscript_tex):
    p = e1["paired_vs_rho0.9"]
    r0, r15 = p["0.0"], p["1.5"]
    lo, hi = r0["clean"]["ci95"]
    ci0 = f"$95\\%$ CI $[{_f(lo)},{_f(hi)}]$"
    # abstract and Sec. V-A quote the same contrast
    assert f"removing the recurrence costs ${_f(-r0['clean']['mean_diff'])}$ balanced accuracy, BA, {ci0}" in manuscript_tex
    assert f"($\\rho=0$) loses ${_f(-r0['clean']['mean_diff'])}$ BA ({ci0})" in manuscript_tex
    c, s = r15["clean"], r15["signal"]
    assert (f"$\\rho=1.5$ loses ${_f(-c['mean_diff'])}$ ($[{_f(c['ci95'][0])},{_f(c['ci95'][1])}]$; "
            f"${_f(s['mean_diff'])}$, $[{_f(s['ci95'][0])},{_f(s['ci95'][1])}]$, with $30\\%$ of electrodes removed")\
        in manuscript_tex
    s0 = r0["signal"]
    assert (f"$\\rho=0$ contrast under $30\\%$ removal (${_f(s0['mean_diff'])}$, "
            f"$[{_f(s0['ci95'][0])},{_s(s0['ci95'][1])}]$)") in manuscript_tex
    # "Between rho = 0.3 and 1.2 the differences from rho = 0.9 are within noise"
    for rho in ("0.3", "0.6", "1.2"):
        lo, hi = p[rho]["clean"]["ci95"]
        assert lo < 0 < hi


def test_order_parameter_statements(e1, manuscript_tex):
    dmg = {float(k): v for k, v in e1["damage"].items()}
    grid = sorted(dmg); vals = np.array([dmg[r] for r in grid])
    # rho* is the half-maximum crossing, interpolated on the 0.1 grid
    half = vals.max() / 2; i = int(np.argmax(vals >= half))
    rho_star = grid[i - 1] + (half - vals[i - 1]) * (grid[i] - grid[i - 1]) / (vals[i] - vals[i - 1])
    assert abs(rho_star - 0.82) < 0.01
    assert "its half-maximum crossing is $\\rho^\\ast\\approx0.82$" in manuscript_tex
    # "with its largest increment between rho = 0.8 and 0.9"
    k = int(np.argmax(np.diff(vals)))
    assert (grid[k], grid[k + 1]) == (0.8, 0.9)
    assert "largest increment between $\\rho=0.8$ and $0.9$" in manuscript_tex
    # firing rate "0.06 at rho = 0.6, 0.12 at rho = 0.9"
    rate = {float(k): v for k, v in e1["firing_rate"].items()}
    assert f"(${_f(rate[0.6], 2)}$ at $\\rho=0.6$, ${_f(rate[0.9], 2)}$ at $\\rho=0.9$)" in manuscript_tex
    # damage relative to 2r(1-r): 0 at rho = 0, 0.72 by rho = 0.3, within 0.72-0.84 through 1.5
    norm = {r: dmg[r] / (2 * rate[r] * (1 - rate[r])) for r in rate}
    assert _f(norm[0.0], 2) == "0.00" and _f(norm[0.3], 2) == "0.72"
    assert all(0.72 <= round(norm[r], 2) <= 0.84 for r in (0.3, 0.6, 0.9, 1.2, 1.5))
    assert "rises from $0$ at $\\rho=0$ to $0.72$ by $\\rho=0.3$ and stays within $0.72$--$0.84$ through $1.5$" in manuscript_tex


# --- Sec. V-A: controls (E5) and the pooled-PCA sensitivity check -----------

def test_controls_paragraph(e5, manuscript_tex):
    tb = e5["temporal_binning"]
    b1 = tb["clean"]["BSC1"]
    assert f"BA ${_f(b1['BA'])}$ $[{_f(b1['ci95'][0])},{_f(b1['ci95'][1])}]$" in manuscript_tex
    d, d30 = tb["clean"]["BSC6_minus_BSC1"], tb["signal30"]["BSC6_minus_BSC1"]
    assert (f"${_s(d['mean_diff'])}$ BA ($95\\%$ CI $[{_s(d['ci95'][0])},{_s(d['ci95'][1])}]$) clean and "
            f"${_s(d30['mean_diff'])}$ ($[{_s(d30['ci95'][0])},{_s(d30['ci95'][1])}]$)") in manuscript_tex
    null = e5["permutation_null"]
    means = sorted(_f(v["mean"], 2) for v in null.values())
    assert f"mean BA ${means[0]}$ to ${means[-1]}$" in manuscript_tex
    assert max(v["sd"] for v in null.values()) <= 0.024 and "(SD at most $0.024$" in manuscript_tex
    assert _f(max(v["max"] for v in null.values()), 2) == "0.39" and "maximum $0.39$)" in manuscript_tex
    k = [v["BA"] for v in e5["pca_components"].values()]
    assert f"components give ${_f(min(k))}$--${_f(max(k))}$" in manuscript_tex


# --- Sec. V-B: fill-rule contrasts (E2) --------------------------------------

def test_fill_rule_paragraph(e2, aggregate, manuscript_tex):
    pr = e2["paired_ERPwindow_minus_Reservoir_30"]
    z = pr["zero"]
    assert (f"${_s(z['mean_diff'])}$ BA ($95\\%$ CI $[{_s(z['ci95'][0])},{_s(z['ci95'][1])}]$) under zero-fill") \
        in manuscript_tex
    others = [pr[f]["mean_diff"] for f in ("mean", "knn", "spatial")]
    assert f"and ${_s(min(others))}$ to ${_s(max(others))}$ under the three in-distribution fills" in manuscript_tex
    assert all(pr[f]["ci95"][0] > 0.04 for f in ("mean", "knn", "spatial"))
    mz = e2["mean_minus_zero_30"]
    for name, label in (("ERP-window", "ERP-window"), ("Band-power", "band-power")):
        m = mz[name]
        assert f"${_s(m['mean_diff'])}$ ($[{_s(m['ci95'][0])},{_s(m['ci95'][1])}]$) for {label}" in manuscript_tex
    r = mz["Reservoir"]
    assert f"$-{_f(abs(r['mean_diff']))}$ ($[{_s(r['ci95'][0])},{_s(r['ci95'][1])}]$) for the reservoir" in manuscript_tex
    # "Across 10-50% dropout the reservoir's two constant-fill scores agree within 0.016 BA"
    cur = e2["curve_BA"]["Reservoir"]
    assert max(abs(cur["mean"][lvl] - cur["zero"][lvl]) for lvl in cur["zero"]) <= 0.016
    # kNN and spatial at 30%
    d30 = e2["dropout_30"]
    for name, label in (("ERP-window", "(ERP-window)"), ("Band-power", "(band-power)"), ("Reservoir", "(reservoir)")):
        assert (f"${_f(d30['knn'][name]['drop_BA'])}$/${_f(d30['spatial'][name]['drop_BA'])}$ {label}") \
            in manuscript_tex
    # kNN at 50% "ERP-window most (+0.13 BA at 50%, [+0.09, +0.16])"
    k50 = e2["fill_minus_zero"]["ERP-window"]["knn"]["50"]
    assert f"(${_s(k50['mean_diff'], 2)}$~BA at $50\\%$, $[{_s(k50['ci95'][0], 2)},{_s(k50['ci95'][1], 2)}]$)" \
        in manuscript_tex
    # "97% under signal-level removal" for the reservoir at 30%
    e4 = aggregate("e4_signal_perturbations.json")["BA"]
    ret = e4["remove_0.3"]["Reservoir"]["BA"] / e4["clean"]["Reservoir"]["BA"]
    assert round(100 * ret) == 97 and "$97\\%$ under signal-level removal" in manuscript_tex
