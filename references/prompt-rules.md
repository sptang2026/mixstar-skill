# 提示词与计划字段

## 单张同框照

绑定原始人像，逐项加入：

1. 作品原名、年份、所选真实场景（或明确的原创场景）。
2. 将上传者作为新人物融入场景；面部身份匹配原始人像，避免变为通用模特脸。
3. 同框角色及演员，匹配该作品中的年代、发型、服装与外观。
4. 上传者和搭档同时在场，视线、动作、空间和接触自然。
5. 原片摄影语言、真实光照、原片色彩、纹理及自然35mm颗粒。
6. 目标比例与清晰度；准确分辨率以工具实际参数为准。
7. 排除水印、字幕、签名、日期、黑边、分屏、单人独照、畸形人脸；服装设定图不适用“双人”限制。

默认同场景摄影变化：
- 第1张：最有表现力、可作海报的构图，画面无文字。
- 第2张：不同机位与情绪瞬间。
- 第3张：不同光线与人物站位，仍忠于同一场景。

不要固定把前两张硬拆成“结盟”和“冲突”两条对立剧情分支，保持同一场景的不同摄影视角即可。

## build_plan.py

脚本可选，仅组装提示词与真实参考图标识，不调用图像服务。
运行时目录取技能所在目录，输入路径取用户自己的session文件。
输出写到标准输出；需要留存时自行指定重定向目标并遵守宿主存储规则。

generate输入：
```json
{
  "operation": "generate",
  "portrait": "/absolute/path/portrait.png",
  "movieTitle": "用户已确认的作品名",
  "movieYear": "用户已确认的年份",
  "character": "用户选定或授权代选的角色",
  "actor": "已核实的演员",
  "sceneDescription": "该角色确实出场的场景描述",
  "sceneKind": "actual",
  "mode": "DIRECTOR",
  "aspectRatio": "16:9",
  "resolution": "1K",
  "numImages": 1
}
```

sceneKind可取actual或original；该标记来自前面的事实核验，脚本本身不判断电影事实。
mode可取DIRECTOR或SURPRISE；SURPRISE场景由Agent先代选后传入，脚本不随机猜剧情。
portrait既可为真实路径，也可为宿主支持的不透明图片引用；脚本只能核验非空，Agent必须确认工具能读取。
movieYear与actor可省略；character与sceneDescription必须先确定。
比例与清晰度按选项严格校验；numImages必须为1–3之间的整数。

后续操作输入：
```json
{
  "operation": "refine",
  "instruction": "只调整灯光，保持两人身份和服饰",
  "source": {
    "image": "/absolute/path/selected-frame.png",
    "portrait": "/absolute/path/original-portrait.png",
    "prompt": "该成片生成时的原提示词",
    "movieTitle": "原作品名",
    "aspectRatio": "16:9",
    "resolution": "1K"
  }
}
```

operation改为retake时不需要instruction；refine仅在设置`includeIdentity: true`时要求并附加`source.portrait`；改为sheet时生成3张9:16服装参考图。
source应来自用户明确选中的成功成片，不能拿失败任务或别张图代替。
脚本为sheet输出两个具名参考（costume、identity）；由适配层映射实际工具参数。
