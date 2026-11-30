# Fashion-MNIST dataset catalog entry

**Registry ID:** `fashion-mnist`  
**Status:** Verified — cloud download and structural validation passed  
**Role:** Sole initial MLForge benchmark

## Identity and attribution
- **Name:** Fashion-MNIST
- **Creators:** Han Xiao, Kashif Rasul, Roland Vollgraf
- **Origin:** Zalando article images; published by Zalando Research
- **Canonical repository:** https://github.com/zalandoresearch/fashion-mnist
- **Pinned source revision:** `b2617bb6d3ffa2e429640350f613e3291e10b141`
- **Paper:** Xiao, H., Rasul, K., and Vollgraf, R. (2017). *Fashion-MNIST: a Novel Image Dataset for Benchmarking Machine Learning Algorithms*. https://arxiv.org/abs/1708.07747
- **License notice:** The upstream repository publishes an MIT license, Copyright © 2017 Zalando SE. Preserve the copyright and permission notice in copies/substantial portions and provide attribution. See https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE. This records the upstream repository's declared license; downstream users remain responsible for reviewing applicable rights and terms.

## Verified dataset contract
| Property | Verified value |
|---|---|
| Total examples | 70,000 |
| Training examples | 60,000 |
| Test examples | 10,000 |
| Image shape | 28 × 28 |
| Channels | 1 (grayscale) |
| Pixel values | Unsigned 8-bit grayscale, 0–255 |
| Classes | 10 |
| Class balance | 6,000 train and 1,000 test examples per class |
| Native format | Four gzip-compressed IDX files |
| Total compressed size | 30,878,645 bytes (29.45 MiB) |

## Label mapping
| Label | Class |
|---:|---|
| 0 | T-shirt/top |
| 1 | Trouser |
| 2 | Pullover |
| 3 | Dress |
| 4 | Coat |
| 5 | Sandal |
| 6 | Shirt |
| 7 | Sneaker |
| 8 | Bag |
| 9 | Ankle boot |

## Pinned retrieval manifest
The verifier downloads all four original archives from the upstream repository at the pinned commit over HTTPS.

| File | Split/content | Compressed bytes | Verified MD5 |
|---|---|---:|---|
| `train-images-idx3-ubyte.gz` | Train images | 26,421,880 | `8d4fb7e6c68d591d4c3dfef9ec88bf0d` |
| `train-labels-idx1-ubyte.gz` | Train labels | 29,515 | `25c81989df183df01b3e8a0aad5dffbe` |
| `t10k-images-idx3-ubyte.gz` | Test images | 4,422,102 | `bef4ecab320f06d8554ea6380940ec79` |
| `t10k-labels-idx1-ubyte.gz` | Test labels | 5,148 | `bb300cfdad3c16e7a12a480ee83cd310` |

The MD5 values are published by the upstream README and also used by torchvision's FashionMNIST loader. They support upstream compatibility and accidental-corruption detection, not modern cryptographic authenticity. The pinned HTTPS source revision provides stable retrieval provenance.

## Storage and handling
- Download only when a cloud execution run needs the dataset.
- Store archives in ephemeral cloud runner/runtime storage, outside the Git working tree.
- Never commit dataset archives or extracted image binaries.
- A missing cache must be recoverable by downloading again.
- Do not upload raw data to Google Drive or send image contents to AI providers.
- Preserve the official train/test split. Any validation subset must be derived from training data only; the official test set remains held out.

## Verification evidence
- **Workflow:** [Fashion-MNIST dataset verification](https://github.com/adhishmodi/MLForge/actions/workflows/verify-fashion-mnist.yml)
- **Successful run:** [Run #3 — 46467072582](https://github.com/adhishmodi/MLForge/actions/runs/46467072582)
- **JSON artifact:** `fashion-mnist-verification-report`, artifact ID `15400473349` (GitHub retention through 2026-12-14)
- **Detailed record:** [VERIFICATION_REPORT.md](VERIFICATION_REPORT.md)

All four archives downloaded successfully. All four upstream MD5 values matched. The IDX image and label headers, exact counts, 28×28 dimensions, label range, per-class distribution, and train/test archive separation passed the 11 recorded assertions.

The verification report establishes source download and data structure only; it does not claim model training or model accuracy.
