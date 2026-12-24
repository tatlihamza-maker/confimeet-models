# ConfiMeet model files

Unmodified copies of the openly licensed models used by the ConfiMeet Android app. The app checks the SHA-256 of every file.
Files are in the [`modeller`](../../releases/tag/modeller) release. Files over 1.9 GB are split into `.0`, `.1` and joined again by the app.

| Model | Author | License | Source |
|---|---|---|---|
| Gemma 4 E2B (LiteRT-LM) | Google DeepMind, litert-community | Apache-2.0 | https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm |
| Gemma 4 E4B (LiteRT-LM) | Google DeepMind, litert-community | Apache-2.0 | https://huggingface.co/litert-community/gemma-4-E4B-it-litert-lm |
| Whisper large-v3-turbo and small (ONNX) | OpenAI; ONNX export by k2-fsa | MIT | https://huggingface.co/csukuangfj/sherpa-onnx-whisper-turbo |
| Whisper large-v3-turbo (LiteRT) | OpenAI; conversion by edkief | MIT | https://huggingface.co/edkief/whisper-large-v3-turbo-litert |
| pyannote segmentation 3.0 (ONNX) | Hervé Bredin, CNRS | MIT | https://huggingface.co/pyannote/segmentation-3.0 |
| CAM++ speaker embedding | 3D-Speaker, Alibaba | Apache-2.0 | https://github.com/modelscope/3D-Speaker |
| Silero VAD | Silero Team | MIT | https://github.com/snakers4/silero-vad |

Full licence texts are in [`licenses`](licenses). The models belong to their authors; this repository is not affiliated with or endorsed by them.

`denetle.py` runs every week. It checks that the copies are complete and unchanged, and opens an issue when the source has a newer file or a related model appears. New models are measured before the app uses them.

The app reads `katalog-1.json` from the release once a week. To ship a new model file without an app update: change it in `modeller.json`, raise `surum`, push.
