# EXP-002 — The Four-Cusped Hypocycloid (Astroid)

- **Experiment ID:** EXP-002
- **Status:** PROPOSED
- **Mathematical category:** Plane curves; nonlinear transfer functions
- **DSP application:** Static waveshaper; initial design goal is a minimal single-state effect with input gain and parallel dry/wet blend

**Legacy identifier:** FS-001 (retired; see [naming conventions](../../00-ADMIN/NAMING-CONVENTIONS.md)).

## Research question and hypothesis

Can mappings derived from the astroid produce useful nonlinear coloration, and how do their curve geometry, input gain, blending, and bandwidth treatment affect the output?

**Hypothesis:** The nonlinear mappings will generate harmonic content from periodic signals. The spectrum and perceived character remain open questions; no listening or measurement results are claimed.

## Mathematical definition

For scale parameter `a` and parameter `t`, the astroid is given by

```text
x(t) = a cos^3(t)
y(t) = a sin^3(t)
```

Its implicit Cartesian equation is

```text
x^(2/3) + y^(2/3) = a^(2/3)
```

For normalized input `x` in `[-1, 1]`, use the upper-half ordinate as

```text
f(x) = (1 - |x|^(2/3))^(3/2)
```

The affine mapping to investigate is

```text
g(x) = 2f(x) - 1
```

The curve is parameterized by `a`; the normalized transfer uses unit input extent. Behavior outside `[-1,1]` remains an implementation decision to test and document.

## Mathematical explanation

The astroid is a four-cusped hypocycloid. The proposed `f` uses the nonnegative upper-half ordinate as a function of absolute input, so it is even: `f(-x) = f(x)`. Direct substitution gives `f(0)=1`, `f(±1)=0`, `g(0)=1`, and `g(±1)=-1`.

Fractional powers yield non-smooth behavior at portions of the domain. Derivative behavior and any relationship to harmonic decay should be derived and measured as part of the experiment. A cusp alone does not establish audible harshness or a particular spectrum.

## Proposed DSP application

Apply `f` or `g` sample by sample. Compare at controlled input gain. Candidate parallel blend:

```text
y = (1 - m) x + m h(G x)
```

where `h` is the selected mapping, `G` is input gain, and `m` is dry/wet mix. Domain handling outside `[-1,1]` and output level matching must be specified in the implementation record.

## Derived equations and transformations

- Base transfer: `f(x) = (1 - |x|^(2/3))^(3/2)`, for `|x| ≤ 1`.
- Affine transfer: `g(x) = 2f(x) - 1`.
- Blend candidate: `y = (1 - m)x + m h(Gx)`.
- Candidate policies for `|x|>1`: saturation before evaluation, clamped extension, or a separately derived extension. Compare and record the selected policy; the given formula is not claimed for all inputs.

## Proposed signal path

Input → input gain → documented domain policy → selected transfer (`f` or `g`) → parallel dry/wet blend → output.

## Implementation

- **Location / revision:** No DSP implementation yet.
- **Behavior implemented:** None.
- **Numerics and edge cases:** Fractional powers at zero and domain boundaries need careful treatment. Define behavior for `|x|>1`; verify finite values and endpoints. Consider precision and denormal handling only as supported by implementation and measurements.

## Parameters and controls

| Parameter | Range / units | Initial role |
|---|---|---|
| Input gain | To be determined; linear or dB | Drive the transfer |
| Dry/wet mix | 0–100% | Parallel blend |
| Mapping | `f` or `g` | Select transfer under study; may initially be a test/build choice |

Keep the initial design minimal rather than developing a large plugin interface. Set exact ranges and defaults after characterization.

## Test methodology

**Not yet performed.** Proposed comparisons:

1. Plot each transfer; inspect numeric values, symmetry, endpoints, and derivatives.
2. Feed sine waves at several frequencies and levels; record output spectra and harmonic amplitudes.
3. Compare mappings with consistent peak and RMS conventions.
4. Sweep input gain and dry/wet mix while recording settings.
5. Compare base-rate and oversampled processing using documented filter and latency policy.
6. Test DC input and biased periodic signals to quantify output DC behavior.
7. Listen to level-matched renders and write observations only after playback.

## Listening observations

Not yet listened to. No listening results are claimed.

## Results and conclusions

- **Mathematical properties:** Formula and endpoint values are stated above; derivative and harmonic-decay analysis is pending.
- **Implemented behavior:** No implementation exists.
- **Measured results:** Not yet measured.
- **Listening results:** Not yet listened to.
- **Conclusion:** The astroid-derived transfers are documented as a candidate waveshaping experiment. Their usefulness and sound remain unverified.

## Open questions and future directions

- What harmonic structures do `f` and `g` produce for controlled inputs?
- How do cusps and other non-smooth points shape harmonic decay and aliasing?
- What is the effect of input gain, and how should level be matched?
- What happens across dry/wet blends, including phase and level interactions?
- Does oversampling improve measured or perceived results, and at what cost?
- How do DC input and input bias affect output?
- Which domain policy outside `[-1,1]` is musically and mathematically defensible?
- Which alternative geometric transformations are worth testing?

## References

- Initial equations and experiment framing: user-provided project brief (2026-12-05).
- External mathematical references and page numbers: not yet added.
