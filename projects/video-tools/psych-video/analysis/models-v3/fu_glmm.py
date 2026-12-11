"""Helper for FEARLESS-UPSETS.md (6 Dec 2026). Random-intercept logistic model fitted by maximum likelihood with Gauss-Hermite quadrature.
y_sk ~ Bernoulli(logistic(X_sk @ b + u_s)), u_s ~ N(0, s^2). Series s, game k."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, log_expit
GH_X, GH_W = np.polynomial.hermite.hermgauss(24)
def fit(X, y, sid, b0=None, fixed_sigma=None):
    sid = np.asarray(sid); X = np.asarray(X, float); y = np.asarray(y, float)
    u_, inv = np.unique(sid, return_inverse=True); ns = len(u_)
    def nll(theta):
        b = theta[:-1]; ls = theta[-1] if fixed_sigma is None else np.log(fixed_sigma)
        s = np.exp(ls); eta = X @ b
        node = np.sqrt(2) * s * GH_X                      # (Q,)
        e = eta[:, None] + node[None, :]                  # (N,Q)
        ll = y[:, None] * log_expit(e) + (1 - y[:, None]) * log_expit(-e)
        L = np.zeros((ns, len(GH_X))); np.add.at(L, inv, ll)
        m = L.max(1, keepdims=True)
        lik = m[:, 0] + np.log((np.exp(L - m) * GH_W[None, :]).sum(1) / np.sqrt(np.pi))
        return -lik.sum()
    k = X.shape[1]; th0 = np.r_[np.zeros(k) if b0 is None else b0, np.log(0.3)]
    r = minimize(nll, th0, method="BFGS")
    # numerical Hessian for SEs
    from scipy.optimize import approx_fprime
    H = np.zeros((len(r.x), len(r.x))); eps = 1e-4
    for i in range(len(r.x)):
        d = np.zeros(len(r.x)); d[i] = eps
        H[i] = (approx_fprime(r.x + d, nll, 1e-5) - approx_fprime(r.x - d, nll, 1e-5)) / (2 * eps)
    H = (H + H.T) / 2
    try: cov = np.linalg.inv(H)
    except Exception: cov = np.full_like(H, np.nan)
    return dict(b=r.x[:-1], sigma=float(np.exp(r.x[-1])), se=np.sqrt(np.clip(np.diag(cov)[:-1], 0, None)), cov=cov[:-1, :-1], nll=float(r.fun), ok=bool(r.success))
