"""Fit a single MvG curve to area-weighted constitutive data, without trajectory output."""
import json
import numpy as np
from scipy.optimize import least_squares

# theta_r, theta_s, KSATFIT (cm/day), alpha (1/cm), lambda, n.
materials = np.array([
    [0.02, 0.427494, 31.225016, 0.021659, 0.98087, 1.734737],
    [0.02, 0.44279, 19.077237, 0.014993, 0.139209, 1.50488],
])
heads = np.arange(-90.0, -59.0, 5.0)
endpoints = materials[:, :3].mean(axis=0)

def curves(material):
    theta_r, theta_s, ksat, alpha, lam, n = material
    m = 1 - 1 / n
    se = (1 + (alpha * abs(heads)) ** n) ** (-m)
    return theta_r + (theta_s - theta_r) * se, ksat * se**lam * (1 - (1 - se ** (1 / m)) ** m) ** 2

theta_target, k_target = np.mean([curves(row) for row in materials], axis=0)

def residual(parameters):
    theta, k = curves(np.r_[endpoints, parameters])
    return np.r_[(theta - theta_target) / 0.01, np.log(k / k_target) / 0.1]

limits = ([0.001, 0.0, 1.05], [0.1, 4.0, 3.0])
fit = least_squares(residual, materials[:, 3:].mean(axis=0), bounds=limits,
                    ftol=1e-12, xtol=1e-12, gtol=1e-12)
assert fit.success and np.all(fit.active_mask == 0)
theta, k = curves(np.r_[endpoints, fit.x])
print(json.dumps({
    "dominant_route": "KSATFIT; KSATEXM disabled",
    "material_fields": ["theta_r", "theta_s", "ksatfit_cm_day", "alpha_per_cm", "lambda", "n"],
    "B01_B03": materials.tolist(), "effective": np.r_[endpoints, fit.x].tolist(),
    "calibration_heads_cm": heads.tolist(), "fit_bounds_alpha_lambda_n": limits,
    "theta_residual_scale": 0.01, "ln_k_residual_scale": 0.1,
    "theta_max_abs_error": float(np.max(abs(theta - theta_target))),
    "k_max_rel_error": float(np.max(abs(k / k_target - 1))),
    "windows": [{"head": h, "rise": rise, "days": 0.5} for h in (-75, -25) for rise in (0, 1)],
}, indent=2))
