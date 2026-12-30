# Listening files

A second copy of the files the Quran Path app downloads for Practice's listening, and of the
library its build needs. The app asks the maker's own site first, and comes here when that
site doesn't have them. Every file is checked against its sha256 before it is used.

Nothing here is ours. All of it is unchanged.

| File | From | Licence |
|---|---|---|
| `listening/v3/models/…/model.onnx` (two) | [Tilawa](https://github.com/yazinsai/tilawa) 2.5.1 | MIT, `listening/v3/LICENSE` |
| `listening/v3/reference/ref-v3.json` | Tilawa 2.5.1, made from the [Tanzil](https://tanzil.net) Quran text with quran-transcript | `listening/v3/NOTICE.md` |
| `listening/v6/models/…` (two) | Tilawa 3.1.0 | MIT, `listening/v6/LICENSE` |
| `listening/v6/reference/ref-v6-45.json` | Tilawa 3.1.0, made from the Tanzil Quran text with quran-transcript | `listening/v6/NOTICE.md` |
| `onnxruntime/…1.24.3.zip` | [ONNX Runtime](https://github.com/microsoft/onnxruntime) 1.24.3, by Microsoft | MIT, `onnxruntime/LICENSE` |

The sources each model was trained on are in Tilawa's model card
([2.5.1](https://github.com/yazinsai/tilawa/blob/v2.5.1/docs/model-card.md),
[3.1.0](https://github.com/yazinsai/tilawa/blob/v3.1.0/docs/model-card.md)) and in each folder's `NOTICE.md`.

| sha256 | File |
|---|---|
| `532f6195f75e4801ce4f99797de891debc5dc6bde27d9cfc4d9a8ab87409533a` | `tilawa-v3-lite-c16-l256-int8` |
| `419d9d508b8898e015043e64611961d63cbcee956f963f965b62f63827058013` | `tilawa-v5-word-microscope-int8` |
| `9e9cdfa8e6cf394306b0980d9a0db33040aa187fbb1ad2c797271eaf555ed077` | `ref-v3.json` |
| `fa3afec750979740f4477cee9837f9fbe07290eea239e11743baddb06f19d8a0` | `tilawa-v6-lite-int8` |
| `292b3eb01361e3d6c43b4ab07f68770026708e74abd0f9b0a91fc95057299a2a` | `tilawa-v6-verifier-int8` |
| `09d628ac59dde4dd5f2c6cb159a3019f1ac95761c012d2eea347991aadc8ee08` | `ref-v6-45.json` |
| `b7eedc45932bac758ffd057cac0feb3f682269e47750b159e4c865145cbf0a8e` | `pod-archive-onnxruntime-c-1.24.3.zip` |

Released apps ask for these by tag: `listening-v3` up to version 3.0.1, and `listening-v6` after it.
Don't move or delete either tag.
