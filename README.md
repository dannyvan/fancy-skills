# fancy-skills

个人 AI Agent 技能（Skills）与可复用执行组件库。通过软链接统一分发到本机 `~/.agents/skills/` 与 `~/.gemini/config/skills/`，使 Antigravity、Grok Build、Muse 及所有 Orca bots 自动继承并持续生长。

## 目录结构

```text
fancy-skills/
├── README.md
├── install.sh                 # 一键软链到 ~/.agents/skills/ 与 ~/.gemini/config/skills/
└── skills/
    └── fancy-pptx/            # 通用 PPT 制作与美化技能（支持多主题）
        ├── SKILL.md
        ├── references/
        │   └── style-guide.md # 内置规范与避坑指南
        └── scripts/
            ├── pptx_kit.py    # 原生 python-pptx 组件库与 qlmanage 逐页验图
            ├── patterns.py    # 版式模板库
            └── check_deck.py  # 静态机械质检脚本
```

## 安装与同步

```bash
git clone git@github.com:dannyvan/fancy-skills.git ~/Work/Codes/github.com/dannyvan/fancy-skills
cd ~/Work/Codes/github.com/dannyvan/fancy-skills
./install.sh
```

换机（如 MacBook）或拉取更新后，执行 `git pull && ./install.sh` 即可全量同步。

## 新增技能规范

1. 在 `skills/<skill-name>/` 下创建 `SKILL.md`（含 YAML frontmatter `name` 与 `description`）。
2. 可复用脚本或模板放在 `skills/<skill-name>/scripts/`，保持与正文解耦。
3. 团队通用规范正本留在飞书知识库，`SKILL.md` 负责触发拉取与执行流程，避免双份维护。
4. 运行 `./install.sh` 验证软链并推送至 GitHub。
