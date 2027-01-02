# mvgpt-site

[![Pages](https://github.com/nenuadrian/mvgpt-site/actions/workflows/pages.yml/badge.svg)](https://github.com/nenuadrian/mvgpt-site/actions/workflows/pages.yml)
[![Website](https://github.com/nenuadrian/mvGPT/actions/workflows/website.yml/badge.svg)](https://github.com/nenuadrian/mvGPT/actions/workflows/website.yml)
[![Stars](https://img.shields.io/github/stars/nenuadrian/mvGPT?style=flat&logo=github&label=stars)](https://github.com/nenuadrian/mvGPT)

This is the built website of mvGPT, a small GPT being built from scratch in PyTorch in a YouTube series, from
pretraining to reinforcement learning. It is deployed to [mvgpt.nenuadrian.com](https://mvgpt.nenuadrian.com), and each
deploy replaces what's here.

| Branch | What it has | Where it comes from |
|---|---|---|
| `docs` | the home page, the chat with the model and the docs | [`docs/`](https://github.com/nenuadrian/mvGPT/tree/main/docs) in nenuadrian/mvGPT, pushed by the workflow there |
| `main` | the episodes | the repository the videos are made in |

A push to one of them runs `.github/workflows/pages.yml`, where `.github/compose.py` joins them. It
stops when an address in `.github/addresses.txt` has no page, since the videos link to those.

To change the home page, the chat or the docs, open a pull request in
[nenuadrian/mvGPT](https://github.com/nenuadrian/mvGPT). The episodes are also in
[the playlist on YouTube](https://www.youtube.com/playlist?list=PLR-9Y4UPbi8n5DURn9WMeMu3V_EJ7GD-A).
