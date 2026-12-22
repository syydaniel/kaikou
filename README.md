# 开口 Kaikou

<!-- series:head 由 syydaniel/skills 生成，请到那边改 -->
<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/syydaniel/syydaniel/main/assets/banner/kaikou-dark.svg"><img src="https://raw.githubusercontent.com/syydaniel/syydaniel/main/assets/banner/kaikou-light.svg" width="100%" alt="开口：让克隆的声音，一开口就说人话"></picture>
<!-- /series:head -->

**让克隆的声音，一开口就说人话。**

开源的声音克隆模型已经很强了，可同一个人、同一个模型，做出来的效果可以相差非常远。AI 味不光藏在字里，还藏在声音里：录音的环境、参考的讲法、挑哪一遍、稿子怎么写、后期怎么收，每一步都会留下痕迹。

开口是一个给 AI 助手（Claude Code、Codex 等）用的 skill，把这一整条流程交给它：

1. **录音与预处理**：先空录 5 秒量底噪，环境不行先换环境；清理参考，回声重时去混响。
2. **分场景录参考**：讲解、聊天、讲故事、中英夹杂、有劲的开场，做什么内容用什么讲法。
3. **克隆**：本地运行三个没有情绪开关、允许商用的开源模型（Qwen3-TTS、VoxCPM1.5、LongCat-AudioDiT），一句一句生成，每句 4 遍。
4. **挑句**：另一个 AI 回听，先看念对，再看像不像，最后看和前后句协不协调。
5. **改文案**：配出来听，哪句一听就是 AI 就改哪句；句子说完整、多用双字词、长短穿插、语气词和口头禅挑着放、成语俗语点到为止。
6. **后期**：变速不变调、停顿按意思重排、逐句响度拉平、轻处理。
7. **音效设计**（可选）：空谷回响、老式录音机、水下说话。

和只改稿子的去 AI 味工具不同，开口管的是从录音到成片的整条链。

<!-- series:card 由 syydaniel/skills 生成，请到那边改 -->
| 一眼看懂 | |
| --- | --- |
| 什么时候用 | 要用自己的声音配旁白，并且愿意花时间把它做到像真人 |
| 什么时候用别的 | 不想碰命令行，或者用的是 Windows，用[声音克隆傻瓜包](https://github.com/syydaniel/shaguokelong-qwen-tts)；只想改稿子，不配音，用[人味](https://github.com/syydaniel/renwei) |
| 装好以后这样说 | 「用开口，帮我用自己的声音配这段旁白」 |
| 要准备什么 | 约 20 分钟录音，三个克隆模型都在本机跑 |
| 什么电脑 | Apple 芯片的 Mac |
| 哪里要你点头 | 录音、挑参考、听成品时请你听 |
| 看视频 | [B 站主页](https://space.bilibili.com/437321627) |

装它，或者更新它（已经装过的会更新到最新，你自己的配置不会动）：

```bash
curl -fsSL https://raw.githubusercontent.com/syydaniel/skills/main/install.sh | bash -s -- kaikou
```

<sub>**Kaikou.** Makes a cloned voice sound like a person, from recording to final audio. Needs: About 20 minutes of recording; three cloning models run locally. Runs on: Apple silicon Mac.</sub>
<!-- /series:card -->

## 安装

把这个仓库的地址发给你的 AI 助手，跟它说"帮我安装这个 skill"。或者手动：

```bash
git clone https://github.com/syydaniel/kaikou ~/.claude/skills/kaikou
pip install -r ~/.claude/skills/kaikou/tools/requirements.txt
python ~/.claude/skills/kaikou/tools/doctor.py
```

然后跟 AI 说："用开口，帮我用自己的声音配这段旁白。"

## 需要什么

- 苹果芯片的 Mac（三个克隆模型通过 mlx-audio 本地运行；其他平台见 `tools/doctor.py` 给的替代办法）。
- 大约 20 分钟的录音时间（手机语音备忘录就够）。
- 不需要联网调用任何付费接口。

## 目录

```
SKILL.md        给 AI 看的总说明
docs/           每一步的规矩和原因
tools/          录音页、参考清理、克隆、回听打分、稿子检查、停顿和变速、音效
```

<!-- series:foot 由 syydaniel/skills 生成，请到那边改 -->
## 搭着用

- **[卡字](https://github.com/syydaniel/kazi)**：先用开口配出旁白，再交给卡字让画面跟着声音走。
- **[人味](https://github.com/syydaniel/renwei)**：配出来听着像 AI 的句子，先用人味改稿再重配。

<sub>同系列：写稿和声音 [人味](https://github.com/syydaniel/renwei) · 开口 · [声音克隆傻瓜包](https://github.com/syydaniel/shaguokelong-qwen-tts)；画面 [卡字](https://github.com/syydaniel/kazi) · [真实感开关](https://github.com/syydaniel/zhenshi-kaiguan) · [小卡](https://github.com/syydaniel/xiaoka)；音乐和卡点 [曲风环游](https://github.com/syydaniel/qufeng-huanyou) · [地理线作曲](https://github.com/syydaniel/dilixian-zuoqu) · [人脸对齐快剪](https://github.com/syydaniel/face-aligned-montage)；整条流程 [套娃](https://github.com/syydaniel/taowa) · [剧组](https://github.com/syydaniel/juzu) · [对话变技能](https://github.com/syydaniel/duihua-bian-jineng)。拿不准用哪个，看[怎么选](https://github.com/syydaniel/skills#怎么选)。</sub>
<!-- /series:foot -->

## 许可

MIT。三个克隆模型各自的许可：Qwen3-TTS 和 VoxCPM 是 Apache-2.0，LongCat-AudioDiT 是 MIT，都允许商用；用之前请再看一眼它们的最新许可。克隆别人的声音之前，请先取得本人同意。
