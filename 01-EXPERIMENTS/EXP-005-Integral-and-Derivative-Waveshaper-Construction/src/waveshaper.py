"""Analytical references and numerical calculus methods for EXP-005."""

from collections.abc import Callable

import numpy as np

ArrayFunction = Callable[[np.ndarray], np.ndarray]


def sine_function(x: np.ndarray) -> np.ndarray:
    return np.sin(np.asarray(x, dtype=np.float64))


def sine_integral_from_zero(x: np.ndarray) -> np.ndarray:
    values = np.asarray(x, dtype=np.float64)
    return 1.0 - np.cos(values)


def quadratic_function(x: np.ndarray) -> np.ndarray:
    values = np.asarray(x, dtype=np.float64)
    return values * values


def quadratic_integral_from_zero(x: np.ndarray) -> np.ndarray:
    values = np.asarray(x, dtype=np.float64)
    return values * values * values / 3.0


def central_difference(antiderivative: ArrayFunction, x: np.ndarray, step: float) -> np.ndarray:
    """Estimate G'(x) as (G(x+h)-G(x-h))/(2h), without domain clamping."""
    if not np.isfinite(step) or step <= 0.0:
        raise ValueError("differentiation step must be finite and positive")
    values = np.asarray(x, dtype=np.float64)
    return (antiderivative(values + step) - antiderivative(values - step)) / (2.0 * step)


def trapezoidal_integral_from_zero(
    function: ArrayFunction, x: np.ndarray, panels: int
) -> np.ndarray:
    """Composite trapezoidal approximation to integral_0^x f(u) du.

    Each requested endpoint uses `panels` equal subintervals. Negative x uses
    a negative signed step, so the orientation of the definite integral is kept.
    """
    if not isinstance(panels, int) or panels < 1:
        raise ValueError("panel count must be a positive integer")
    endpoints = np.asarray(x, dtype=np.float64)
    fractions = np.linspace(0.0, 1.0, panels + 1, dtype=np.float64)
    ordinates = function(endpoints[..., np.newaxis] * fractions)
    interior_sum = np.sum(ordinates[..., 1:-1], axis=-1)
    endpoint_sum = 0.5 * (ordinates[..., 0] + ordinates[..., -1])
    return (endpoints / panels) * (endpoint_sum + interior_sum)


EXAMPLES: dict[str, dict[str, ArrayFunction]] = {
    "sine": {
        "function": sine_function,
        "antiderivative": sine_integral_from_zero,
        "derivative_reference": sine_function,
    },
    "quadratic": {
        "function": quadratic_function,
        "antiderivative": quadratic_integral_from_zero,
        "derivative_reference": quadratic_function,
    },
}
