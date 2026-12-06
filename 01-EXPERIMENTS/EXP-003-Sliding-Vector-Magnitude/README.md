# EXP-003 — Sliding Vector Magnitude

- **Experiment ID:** EXP-003
- **Status:** PROPOSED
- **Mathematical category:** Nonlinear DSP; discrete-time signal transformation
- **Origin:** Mathematical exploration of the Euclidean vector magnitude formula
- **Researcher:** Isomatic Sound

**Legacy identifier:** FS-002 (retired; see [naming conventions](../../00-ADMIN/NAMING-CONVENTIONS.md)).

## Research question and hypothesis

What happens when consecutive audio samples are treated as components of a vector and the vector magnitude is computed for each sliding window?

The supplied research notes propose that this operation may change waveform shape and harmonic composition. These are hypotheses to investigate, not measured or heard results. Its musical usefulness and sonic character remain unknown.

## Mathematical definition

The Euclidean magnitude of a three-dimensional vector with components `a`, `b`, and `c` is

```text
|V| = sqrt(a^2 + b^2 + c^2)
```

For a discrete-time audio signal, assign consecutive samples to those components:

```text
a = x[n]
b = x[n-1]
c = x[n-2]
```

The proposed three-sample transformation is therefore

```text
y[n] = sqrt(x[n]^2 + x[n-1]^2 + x[n-2]^2)
```

It is evaluated once per input sample. At a sample rate of 44,100 Hz, the operation is evaluated 44,100 times per second.

## Mathematical explanation

The output is nonnegative because it is the square root of a sum of squares:

```text
y[n] >= 0
```

It depends on the current sample and two preceding samples, so it has a short sample history and is not a memoryless waveshaper. Although it is positively homogeneous for nonnegative scale factors, it is not an additive linear transformation of the input sequence. The mapping also discards the signs of the individual samples.

A positive DC component is expected for ordinary non-silent signals because the output is nonnegative. Measure the actual DC component for selected input signals; no measured value is claimed.

## Proposed DSP application

Treat the sliding magnitude as a nonlinear, memory-dependent audio transformation. Begin with the exact three-sample equation, without normalization, filtering, or additional saturation. Observe whether the output behaves more like a distortion, an amplitude-envelope-like signal, or something else through measurement and listening.

## Derived equations and transformations

For a window of `N` consecutive samples, the proposed generalization is

```text
y[n] = sqrt(Σ_{k=0}^{N-1} x[n-k]^2)
```

The supplied notes list these comparison lengths:

| Window length | Description |
|---:|---|
| 1 | Absolute value of the current sample |
| 2 | Magnitude of two consecutive samples |
| 3 | Original proposed experiment |
| 8 | Eight-sample window |
| 32 | Thirty-two-sample window |

Window length may affect waveform and amplitude. Normalization across window lengths is a proposed later comparison, not part of the initial baseline.

A further proposed extension is the `p`-norm:

```text
y[n] = (Σ_{k=0}^{N-1} |x[n-k]|^p)^(1/p)
```

Alternative norms and window arrangements are future explorations after the baseline operation is understood.

## Proposed signal path

```text
Input → Three-Sample Magnitude → Output
```

The initial path does not include normalization, filtering, DC removal, or saturation.

## Implementation

- **Location / revision:** No implementation yet.
- **Behavior implemented:** None; the experiment is awaiting implementation.
- **Numerics and edge cases:** No implementation choices have been made. Do not infer runtime behavior from the proposed equation.

## Parameters and controls

No controls are proposed for the initial baseline. The initial window length is three samples. Other window lengths and normalization may be investigated later as separate comparisons.

## Test methodology

**Not yet performed.** The supplied notes propose beginning with the exact three-sample formula and testing these signals:

1. 100 Hz sine wave.
2. 1 kHz sine wave.
3. 5 kHz sine wave.
4. White noise.
5. A recorded musical instrument.
6. Speech.

Capture and compare the input and output waveforms, frequency spectra, DC offset, peak amplitude, and RMS amplitude, using an oscilloscope and spectrum analyzer. Do not add normalization, filtering, or saturation to the initial baseline. Those can be examined independently after the baseline behavior is documented.

## Listening observations

Not yet listened to. No listening results are claimed.

## Results and conclusions

- **Mathematical properties:** The formula is nonnegative and depends on the current and two previous samples. These properties follow directly from the definition.
- **Implemented behavior:** No implementation exists.
- **Measured results:** Not yet measured.
- **Listening results:** Not yet listened to.
- **Conclusion:** The Euclidean vector magnitude has been proposed as a sliding, three-sample discrete-time transformation. Its musical usefulness and sonic character remain unknown; implementation, measurement, and listening are pending.

## Open questions and future directions

- Does the transformation preserve musical pitch perception?
- Does it preserve speech intelligibility?
- How does it affect harmonic composition?
- Does it produce useful distortion or primarily amplitude-envelope behavior?
- How does output change with input frequency?
- How does window length affect the result, and how should different lengths be normalized for comparison?
- What happens with complex musical material?
- What DC offset results from controlled inputs, and would a separate DC-removal stage improve the result?
- Can parallel dry/wet blending retain useful characteristics of the original signal?
- How do alternative mathematical norms and sample-window arrangements compare?

## References

- Initial equations, hypotheses, and proposed test plan: user-provided research document (legacy ID FS-002) (2026-12-05).
- External mathematical references: not yet added.
