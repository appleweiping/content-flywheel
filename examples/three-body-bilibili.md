# Example profile · AI-anime on B站 (《三体》IP)

A worked specialization showing how the generic rubric becomes account-specific.
This is the profile the author runs alongside a `video-creation-suite` pipeline
(原创 / 二创 / 分析). Treat it as an illustration, not a prescription.

## Platform metrics that matter (B站)

Reach band (播放量级) · retention (完播率) · like rate (点赞率) ·
three-tap rate (三连率: 点赞+投币+收藏) · danmaku density (弹幕) · new followers (涨粉).

## Specialized dimensions

The generic D4 "niche authority" becomes two concrete things here, because for an
original-work IP channel they are the moat:

- **D4a · 原著考据 (source fidelity).** Settings, timeline, and character behavior
  are accurate enough that 原著党 nod instead of correcting you in 弹幕.
- **D4b · 名场面命中 (canon-moment hit).** Whether the piece lands on a scene the
  audience already has strong feelings about (威慑纪元、面壁、黑暗森林…).

And a platform dimension worth testing as D7:

- **D7 · 弹幕设计 (danmaku bait).** Did you plant a line people will 接龙 or argue
  about? On B站 danmaku is a retention multiplier, not just a vanity metric.

## Production hand-off

Score and lock the prediction on the rendered draft from your pipeline *before*
upload. The upgrade path for voice and reach:

- Voice: Edge-TTS → CosyVoice / F5-TTS character cloning (consistent 罗辑 voice).
- Reach: WhisperX multilingual subtitles to take the work to YouTube.

(See [voice-pro](https://github.com/abus-aikorea/voice-pro).)
