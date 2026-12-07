# 潮汕小星球 · CHAOSHAN LITTLE PLANET

《潮汕小星球｜正月回老家，把英歌队喊齐》的 Game Jam 独立版。
**2026 Wenzhou-Kean Game Lab Game Jam** 参赛项目，主题 **FATE / 缘**。

- 团队：**李永志 · 李笑涵 · 黄子婧 · 李沐彤**
- 原版发布：**Maker Jackie**（B站 Toy；来源记录见 NOTICE.md）
- 试玩 Demo：<https://chnoorlee.github.io/chaoshan-little-planet/>
- 代码仓库：<https://github.com/chnoorlee/play-jam-2>

## 提交包

比赛材料在 `submission_package/`：

| 文件 | 用途 |
|---|---|
| `Chaoshan_Little_Planet_GameJam_Complete.pdf` | **发送这个**：4 页（封面 + 2 页说明 + 1 页已签名 AI 声明） |
| `Chaoshan_Little_Planet_GameJam_Submission.pdf` | 3 页设计文档（单独版） |
| `AI_Use_Statement.pdf` | 1 页 AI 使用声明，四位成员签名已嵌入，日期 2026.12.8 |
| `Chaoshan_Little_Planet_GameJam_Package.zip` | 以上文件的压缩包（备用） |
| `README_SUBMISSION.txt` | 发送前检查清单与邮件主题建议 |

提交要求：**2026-12-10 17:00 前，一个文件**发到 `xukediebian@gmail.com`。
推荐附件：`Chaoshan_Little_Planet_GameJam_Complete.pdf`。

## 本地运行

```bash
python tools/serve.py 8080
# 打开 http://127.0.0.1:8080/
```

可选参数：`?lang=zh` / `?lang=en`、`?skipintro=1`（跳过缘起）。

## 目录

```text
index.html                游戏入口（独立构建）
assets/                   Vite 打包的 JS / CSS
audio/                    场景音与潮州话词音
cards/                    32 张美食 / 老物件插画卡
ground/                   小星球地面贴图
models/                   人物与道具模型
textures/                 世界图集
gamejam/                  Fate 主题层（缘起、六条缘线、缘圆）
tools/serve.py            本地静态服务器
submission_package/       比赛提交包（最终 PDF / 签名 / zip）
NOTICE.md                 原作与音频授权说明
```

## Game Jam Edition 改动

- 移除 B 站外层跳转防护与 `toy-sdk`，可在任意静态服务器独立运行
- 非中文浏览器默认英文，支持 `?lang=zh` / `?lang=en`
- 新增 Fate 主题层（不修改游戏原逻辑）：
  - 开场「缘起」：阿鸿最后一次当头槌，天黑前把六个人喊回来
  - 右侧「缘」面板：读取存档 `chaoshan:story:v1`，六条缘线随招募点亮
  - 六人齐显示「缘圆 / FULL CIRCLE」
  - 中英双语，跟随游戏内语言切换

## 版权

故事、人物、美术与声音的署名与授权见 [NOTICE.md](NOTICE.md) 与游戏内「制作信息」页。
除原作者明确授权的范围外，不得再分发本仓库中的美术、音频与文本资源。
