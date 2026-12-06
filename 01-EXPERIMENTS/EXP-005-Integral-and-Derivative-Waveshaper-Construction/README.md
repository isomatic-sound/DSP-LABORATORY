# EXP-005 — Integral and Derivative Waveshaper Construction

## 1. Experiment ID and title

- Experiment ID: EXP-005
- Title: Integral and Derivative Waveshaper Construction
- Created / updated: 2026-12-06

## 2. Research category

Nonlinear Waveshaping / Calculus / Mathematical Signal Processing

## 3. Status

VALIDATED

## 4. Objective

Investigate how integration and differentiation can be used to construct static waveshaping transfer functions.

The experiment will compare three approaches:

1. Applying a mathematical function directly as a waveshaper.
2. Integrating a mathematical function and using the resulting antiderivative as a waveshaper.
3. Defining a mathematical function as an antiderivative and differentiating it to obtain a waveshaping function.

Research questions:

- How does using an antiderivative as a transfer function change the resulting waveshape?
- Can differentiation be used to derive new waveshaping functions from mathematical expressions?
- How do the resulting transfer curves affect audio waveforms and frequency spectra?
- What audible differences exist between the original function and its integral?
- How do integration constants, integration bounds, and numerical differentiation affect the results?

This experiment focuses on mathematical relationships and observable DSP behavior, not on designing a finished audio effect.

## 5. Background and mathematical foundation

### 5.1 Static waveshaping

A static waveshaper applies a mathematical function to each input sample:

\[
y[n] = f(x[n])
\]

The transfer function describes the relationship between input amplitude and output amplitude.

A nonlinear transfer function can generate additional harmonics and alter the timbre of an audio signal.

### 5.2 Integration

An antiderivative of a function \(f(x)\) is a function \(F(x)\) whose derivative equals \(f(x)\):

\[
F(x)=\int f(x)\,dx
\]

For a definite integral with a fixed lower bound of zero:

\[
F(x)=\int_0^x f(u)\,du
\]

This represents accumulated signed area between the function and the horizontal axis.

The integration constant is fixed by choosing the lower bound and therefore setting \(F(0)=0\).

### 5.3 Differentiation

Differentiation measures the instantaneous rate of change of a function:

\[
f(x)=\frac{dF(x)}{dx}
\]

Differentiation can recover the original function from its antiderivative.

### 5.4 Fundamental Theorem of Calculus

The relationship between integration and differentiation is expressed by the Fundamental Theorem of Calculus:

\[
\frac{d}{dx}\left(\int_0^x f(u)\,du\right)=f(x)
\]

This provides the mathematical foundation for comparing the original function, its antiderivative, and its recovered derivative.

### 5.5 Initial mathematical examples

**Example A: Sine function**

Original function:

\[
f(x)=\sin(x)
\]

Antiderivative anchored at zero:

\[
F(x)=\int_0^x\sin(u)\,du=1-\cos(x)
\]

Derivative of the antiderivative:

\[
F'(x)=\sin(x)
\]

**Example B: Quadratic function**

Original function:

\[
f(x)=x^2
\]

Antiderivative anchored at zero:

\[
F(x)=\int_0^x u^2\,du=\frac{x^3}{3}
\]

Derivative of the antiderivative:

\[
F'(x)=x^2
\]

These examples demonstrate that the antiderivative itself is a different transfer function from the original function, even though differentiating it recovers the original function.

### 5.6 Established mathematics versus research hypotheses

Established:
- Differentiation of an antiderivative recovers the original function under the usual conditions of the Fundamental Theorem of Calculus.
- Integration accumulates signed area.
- A static nonlinear mapping can alter the harmonic content of an audio signal.

Not yet established:
- Whether the integral-derived transfer functions produce musically useful or interesting results.
- Whether particular function families produce especially interesting sonic differences after integration.
- Whether numerical differentiation introduces measurable or audible artifacts in the intended implementation.

## 6. Hypothesis

Untested hypothesis:

Using the antiderivative of a mathematical function as a waveshaper will produce a distinctly different transfer curve and therefore a different output waveform and spectral distribution from using the original function directly.

A second hypothesis is that constructing waveshapers by differentiating independently selected mathematical expressions will provide a useful method for generating new transfer functions.

The derivative of an antiderivative should reproduce the original function, subject to numerical precision and implementation accuracy.

## 7. Methodology

### Inputs

- Audio test signals.
- Mathematical functions defined over a controlled input domain.
- Original functions, antiderivatives, and derivative-derived functions.

### Initial test functions

1. \(f(x)=\sin(x)\)
2. \(f(x)=x^2\)

Additional functions may be introduced after the initial comparisons.

### Test signals

- Sine wave at a low frequency.
- Sine wave at a higher frequency.
- Triangle wave.
- Sawtooth wave.
- White noise.
- Optional musical sample.

The reference implementation uses deterministic synthetic versions of the first five: 100 Hz sine, 5 kHz sine, 220 Hz triangle, 220 Hz sawtooth, and PCG32 uniform white noise (seed 999, stream 54). No musical sample is included.

### Controls

- Identical input signals for every comparison.
- Identical sample rate.
- Identical input gain.
- Identical playback level where practical.
- No automatic output normalization during primary measurements.
- Record any DC removal or output normalization as a separate test condition.

### Measurement setup

Capture:

- Input waveform.
- Output waveform.
- Transfer curve.
- Frequency spectrum.
- Peak output level.
- DC offset.
- Numerical error between analytically expected and computed results.

### Procedure

1. Plot the original mathematical function over the chosen input domain.
2. Plot its antiderivative using an integration lower bound of zero.
3. Plot the derivative of the antiderivative.
4. Compare all three transfer curves.
5. Feed identical test signals through each transfer function.
6. Capture output waveforms and spectra.
7. Compare the original function against the integral-derived function.
8. Compare the analytically expected derivative against the numerically computed derivative.
9. Repeat using the second mathematical example.
10. Document unexpected behavior and observations.

## 8. Algorithm specification

### Processing modes

**Mode A: Direct Function**

\[
y[n]=f(x[n])
\]

Apply the original mathematical function directly to each input sample.

**Mode B: Integral-Derived Function**

\[
y[n]=F(x[n])
\]

Where:

\[
F(x)=\int_0^x f(u)\,du
\]

Use the antiderivative itself as the transfer function.

**Mode C: Derivative-Derived Function**

\[
y[n]=G'(x[n])
\]

Define a separate mathematical function \(G(x)\), then differentiate it to construct the transfer function.

For the initial example:

\[
G(x)=\frac{x^3}{3}
\]

\[
G'(x)=x^2
\]

### Numerical implementation

Where analytical expressions are available, use them as the reference implementation.

For numerical differentiation, investigate central differences:

\[
G'(x)\approx\frac{G(x+h)-G(x-h)}{2h}
\]

The step size \(h\) must be configurable for numerical validation.

For numerical integration, use a documented numerical integration method if an analytical antiderivative is unavailable.

### Parameters

- Function selection.
- Input gain.
- Input domain.
- Numerical differentiation step size.
- Integration method.
- Optional output gain.
- Optional DC removal for separately identified tests.

### Edge cases

- Input values outside the selected mathematical domain.
- Numerical differentiation near domain boundaries.
- Numerical overflow.
- Very small differentiation step sizes.
- Integration constants and integration bounds.
- Output DC offset.
- Output values exceeding the nominal audio range.

Do not silently clamp output values. Record the actual mathematical output and handle any audio-range limitations explicitly.

## 9. Implementation

- Location / revision: `src/` in this experiment directory; not committed.
- Implementation status: IMPLEMENTED; computational tests pass. Listening has not been performed.
- Behavior: A small NumPy reference compares direct functions, numerical definite integrals anchored at zero, and central-difference derivatives of the analytical antiderivatives. It generates transfer curves, waveform and spectrum comparisons for five reproducible synthetic signals, and numerical error measurements.
- Numerics and edge cases: Analytical expressions are the references. Mode B uses the composite trapezoidal rule with a configurable number of equal panels per endpoint. Mode C uses the central difference with a configurable positive step. The transfer domain is `[-1, 1]`; numerical integration preserves the signed integration orientation. Inputs are not clamped, and values outside nominal audio range remain unchanged.
- Execution: From this experiment directory:

```powershell
python -m pip install -r ../../requirements.txt
python -m unittest discover -s tests -v
python src/run_exp005.py --derivative-step 0.0001 --integration-panels 512
```

The runner also accepts `--sample-rate`, `--frames`, `--amplitude`, `--domain-min`, `--domain-max`, and `--domain-points`. NumPy is the only non-standard-library dependency and is already in the laboratory's root requirements. SVG output uses only the standard library.

## 10. Test methodology

### Mathematical validation

For the sine example:

\[
F(x)=1-\cos(x)
\]

Verify:

\[
F'(x)=\sin(x)
\]

For the quadratic example:

\[
F(x)=\frac{x^3}{3}
\]

Verify:

\[
F'(x)=x^2
\]

### Computational validation

- Compare computed derivative values against analytical derivative values.
- Measure numerical differentiation error across the selected input domain.
- Verify that numerical integration agrees with analytical antiderivatives within a defined tolerance.
- Confirm that integration anchored at zero produces \(F(0)=0\).
- Verify repeatability across identical inputs and parameters.
- Check for NaN, infinity, overflow, and invalid domain behavior.

The executed reference suite covers the analytical examples, integration and derivative errors, signed bounds, invalid numerical parameters, unclamped outputs, deterministic signal generation, spectrum dimensions, SVG parsing, and repeatable output metadata. The test log is saved at `results/test_results.txt`.

### Audio validation

- Process identical signals through all three modes.
- Compare waveform shapes.
- Compare frequency spectra.
- Measure DC offset and peak level.
- Optional follow-up: compare with and without DC removal as a separately identified condition. DC removal is not part of this baseline implementation.

## 11. Results

- Computational validation: 9 tests passed. The runner generated all requested plots and a deterministic measurement record.
- Numerical method parameters: 512 trapezoidal panels per integral endpoint; central-difference step `h=1e-4`; transfer domain `[-1,1]` with 2,001 points. These settings are configurable through the runner.

| Function family | Max integration error on transfer domain | Max derivative error on transfer domain | Max integral error on test waveforms | Max derivative error on test waveforms |
|---|---:|---:|---:|---:|
| `sin(x)` | 1.46134e-7 | 1.40253e-9 | 6.17052e-8 | 1.19566e-9 |
| `x^2` | 6.35783e-7 | 3.33365e-9 | 3.25521e-7 | 3.33354e-9 |

Errors are maximum absolute differences from the analytical antiderivative or derivative. The waveform maxima are over the five synthetic test signals. The measurements are numerical results, not listening observations.

- Measured output statistics: `results/measurements.json` records per-signal output peak, mean (DC), RMS, and approximation-error summaries.
- Transfer curves: [transfer-curves.svg](results/transfer-curves.svg)
- Waveform comparisons: [waveform-comparisons.svg](results/waveform-comparisons.svg)
- Frequency spectra: [spectrum-comparisons.svg](results/spectrum-comparisons.svg)
- Numerical measurements: [measurements.json](results/measurements.json)
- Reproducibility record and output checksums: [run_record.json](results/run_record.json)
- Executed unit-test output: [test_results.txt](results/test_results.txt)

## 12. Listening observations

Not yet listened to.

Listening observations must be recorded after actual playback. Do not infer perceived sound from transfer curves or spectrum measurements alone.

## 13. Conclusions

For these examples and numerical settings, the central-difference estimates closely match the analytical derivatives, and the composite trapezoid estimates agree with the analytical integrals within the measured errors above. The results validate this reference implementation computationally; they do not establish musical usefulness or perceptual differences.

Conclusions must distinguish established mathematical identities from measured computational behavior and subjective listening observations.

## 14. Future research

- Investigate other mathematical function families and their antiderivatives.
- Explore piecewise-defined functions.
- Explore polynomial and trigonometric function combinations.
- Investigate the effect of integration constants and different integration bounds.
- Compare analytical and numerical differentiation.
- Investigate repeated integration and differentiation.
- Explore whether integral-derived functions can be combined with other nonlinear transfer functions.
- Investigate normalization and DC removal as independent processing stages.

## References

- Fundamental Theorem of Calculus.
- Standard calculus references covering definite integration, antiderivatives, and differentiation.
- DSP Laboratory mathematical reference collection: add the relevant handbook title, edition, and page numbers after consulting the physical reference.
