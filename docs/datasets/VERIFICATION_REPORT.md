# Fashion-MNIST cloud verification report

**Result:** PASSED  
**Verified at:** 2026-11-30 16:53:40 UTC  
**Repository:** `adhishmodi/MLForge`  
**Branch:** `feat/phase-2-fashion-mnist-verification`  
**Workflow:** [Fashion-MNIST dataset verification](https://github.com/adhishmodi/MLForge/actions/workflows/verify-fashion-mnist.yml)  
**Successful run:** [Run #3 — 46467072582](https://github.com/adhishmodi/MLForge/actions/runs/46467072582)  
**Artifact:** `fashion-mnist-verification-report` (artifact ID `15400473349`, retained by GitHub until 2026-12-14)

## Execution environment

- GitHub-hosted Actions runner (`ubuntu-latest`)
- Python 3.11
- Standard-library-only verifier
- Dataset downloaded to the runner's temporary directory, not the repository working tree
- No GPU, Drive upload, paid infrastructure, or local environment used

## Download results

| Archive | Compressed bytes | Verified MD5 |
|---|---:|---|
| `train-images-idx3-ubyte.gz` | 26,421,880 | `8d4fb7e6c68d591d4c3dfef9ec88bf0d` |
| `train-labels-idx1-ubyte.gz` | 29,515 | `25c81989df183df01b3e8a0aad5dffbe` |
| `t10k-images-idx3-ubyte.gz` | 4,422,102 | `bef4ecab320f06d8554ea6380940ec79` |
| `t10k-labels-idx1-ubyte.gz` | 5,148 | `bb300cfdad3c16e7a12a480ee83cd310` |
| **Total** | **30,878,645 bytes (29.45 MiB)** | **4/4 matched** |

All four archives were downloaded from the pinned Zalando Research repository revision:
`b2617bb6d3ffa2e429640350f613e3291e10b141`.

## Verified dataset structure

| Check | Observed result |
|---|---|
| Training images | 60,000 |
| Training labels | 60,000 |
| Test images | 10,000 |
| Test labels | 10,000 |
| Image dimensions | 28 × 28 |
| Channels | 1 (grayscale) |
| Image IDX magic | 2051 |
| Label IDX magic | 2049 |
| Label range | 0–9 |
| Train image/label counts | Match |
| Test image/label counts | Match |
| Official train/test archives | Separate files |
| Per-class train distribution | 6,000 each |
| Per-class test distribution | 1,000 each |

## Assertion results

All 11 checks in the generated JSON report passed:

1. All four downloads succeeded.
2. All four upstream MD5 checks passed.
3. Image IDX headers are valid.
4. Label IDX headers are valid.
5. Images are 28 × 28.
6. Labels are in the range 0–9.
7. Training image and label counts match.
8. Test image and label counts match.
9. Official 60,000/10,000 split counts are preserved.
10. Both splits have balanced class distributions.
11. Training and test data use their separate official archives.

## Conclusion

The pinned upstream source is reachable from a cloud runtime, all four official archives match the published checksums, and the downloaded IDX files satisfy the recorded structural and label-distribution contract.

**Phase 2 dataset verification acceptance criteria are met.** The official test split remains reserved for final model evaluation; any validation split must be derived only from training data.

## Provenance and limitations

- Upstream project: https://github.com/zalandoresearch/fashion-mnist
- Upstream license notice: MIT, Copyright © 2017 Zalando SE
- Dataset paper: Xiao, Rasul, and Vollgraf (2017), https://arxiv.org/abs/1708.07747
- MD5 is retained because it is the checksum published by the upstream project; it is used here for compatibility and accidental-corruption detection, not as a cryptographic authenticity guarantee.
- This report verifies download and dataset structure only. It does not represent any model training or accuracy result.
