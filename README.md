# 开口 Kaikou

<!-- series:head 由 syydaniel/skills 生成，请到那边改 -->
<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/syydaniel/syydaniel/main/assets/banner/kaikou-dark.svg"><img src="https://raw.githubusercontent.com/syydaniel/syydaniel/main/assets/banner/kaikou-light.svg" width="100%" alt="开口：用自己的克隆声音配旁白"></picture>
<!-- /series:head -->

克隆自己的声音，给视频配旁白。Claude Code 和 Codex 都能用，它会一步一步带着你做。

[![开口那期视频的封面](.github/preview.jpg)](https://www.bilibili.com/video/BV1TQW16BEus/)

我最开始是拿手机随手录了十秒，稿子让 AI 写，配一遍就直接用了，一听就是 AI。后来模型没换过，就是把录音、挑句子、改稿这几样弄仔细了，出来像多了。

几个坑：

- 空调的嗡嗡声、房间的回声、手机自带的降噪，模型全都会学走。开口之前先空录五秒，量一下这个房间行不行。
- 同一句话念四遍，往往只有一两遍能用，有一次它把「不装」念成了「不中」。现在每句都念四遍，让另一个 AI 听写出来跟稿子对。
- 参考音多录几种语气，打乱了盲听着挑。我配讲解视频，挑出来的是聊天那段。
- 句尾别切太急。

要是声音像了，听着还是有 AI 味，先去改稿子，可以用[人味](https://github.com/syydaniel/renwei)。

## 安装

把这个仓库的地址发给你的 AI 助手，让它装。自己动手的话，先装好 uv 和 ffmpeg（`brew install uv ffmpeg`），再跑这几行：

```bash
curl -fsSL https://raw.githubusercontent.com/syydaniel/skills/main/install.sh | bash -s -- kaikou
cd ~/.claude/skills/kaikou
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r tools/requirements.txt
.venv/bin/python tools/doctor.py
```

然后说「用开口，帮我用自己的声音配这段旁白」就开始了。先准备大约 20 分钟录音，手机的语音备忘录就能录。

目前要苹果芯片的 Mac，因为三个模型都是用 mlx-audio 跑的。别的电脑可以先运行 `doctor.py`，它会告诉你有什么替代办法，或者直接用[声音克隆傻瓜包](https://github.com/syydaniel/shaguokelong-qwen-tts)，那个 Windows 也能装。

## 用了哪些模型

Qwen3-TTS、VoxCPM1.5 和 LongCat-AudioDiT，三个都开源，能商用，在自己电脑上跑，不花钱。它们都没有情绪开关。能调情绪的我也试过，要花很多精力，效果还不一定好，后来就没再用了。

配完之后还可以玩一点音效，空谷回响、老式录音机、水下说话，一条命令就能套上。

## 目录

```
SKILL.md        给 AI 看的总说明
docs/           每一步的规矩和原因
tools/          录音页、参考清理、克隆、回听打分、稿子检查、停顿和变速、音效
```

<!-- series:foot 由 syydaniel/skills 生成，请到那边改 -->
讲它的视频在 B 站：[开口是怎么配音的](https://www.bilibili.com/video/BV1TQW16BEus/)。

我做视频用的其他 skill 都放在[这里](https://github.com/syydaniel/skills)。
<!-- /series:foot -->

## 许可

MIT。三个模型各有各的许可，Qwen3-TTS 和 VoxCPM 是 Apache-2.0，LongCat-AudioDiT 是 MIT，都允许商用，不过用之前最好再看一眼它们最新的条款。如果要克隆别人的声音，请先征得本人同意。
