# Current (displacement-based) fields, Table 1 Current column and Fig. 3 stress, as real fields.
# Cc = -iC. The real field is Re(complex field) with C = i Cc, which is what Table 1 prints.
import math


def run(inputs, settings):
    mu, lam, k, Cc = inputs["mu_s"], inputs["lam_s"], inputs["k"], inputs["Cc"]
    xi, eta = inputs["xi"], inputs["eta"]
    e = math.exp(k * eta)
    s, c = math.sin(k * xi), math.cos(k * xi)
    return {
        "u_xi": Cc * (mu + lam) / (2 * mu) * eta * c * e,
        "u_eta": Cc * ((mu + lam) / (2 * mu) * eta - (3 * mu + lam) / (2 * mu * k)) * s * e,
        "sigma_etaeta": Cc * ((mu + lam) * k * eta - (2 * mu + lam)) * s * e,
        # Fig. 3: C i[-(mu+lam) k eta + mu] exp(i k xi) exp(k eta), C = i Cc  ->  Cc[(mu+lam) k eta - mu] cos(k xi) exp(k eta)
        "sigma_xieta": Cc * ((mu + lam) * k * eta - mu) * c * e,
    }
