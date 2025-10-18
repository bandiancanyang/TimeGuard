# 时间管理助手 (Screen Time Manager)

<div align="center">

![Version](https://img.shields.io/badge/version-2.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

一个帮助你管理电脑使用时间的智能桌面软件，专为Windows用户设计

[功能特性](#-功能特性) • [快速开始](#-快速开始) • [使用文档](docs/) • [更新日志](#-更新日志)

</div>

---

## 📖 项目简介

这是一个轻量级的桌面时间管理工具，帮助你：
- 🎮 控制游戏和娱乐时间
- 👀 养成健康用眼习惯
- 🌙 防止深夜过度使用电脑
- 📊 了解自己的电脑使用习惯

适用于需要自律管理电脑使用时间的学生、上班族等各类用户。

## ✨ 功能特性

- ⏰ **智能进程监控** - 自动检测并记录指定程序的运行时间
- 🔔 **灵活提醒系统** - 使用限制提醒、定时休息提醒、禁用时段提醒
- 📊 **可视化统计** - 图表展示使用趋势，了解时间分配
- 🎯 **进度显示** - 彩色进度条直观展示今日使用情况
- 🖥️ **系统托盘** - 后台静默运行，不打扰工作
- 🚀 **简单易用** - 一键添加监控程序，无需复杂配置

## ⚡ 快速开始

### 环境要求

- Python 3.8+
- Windows 系统

### 安装运行

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/Alarm.git
cd Alarm

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行程序
python run.py
```

### 5分钟上手

详见 **[快速开始指南](docs/快速开始.md)**，包含：
- 如何添加监控程序
- 如何设置时间限制
- 如何启用休息提醒
- 常见使用场景示例

## 📁 项目结构

```
Alarm/
├── src/                    # 源代码
│   ├── main.py            # 主程序入口
│   ├── core/              # 核心功能模块
│   │   ├── config.py      # 配置管理
│   │   ├── database.py    # 数据库管理
│   │   └── monitor.py     # 进程监控
│   └── ui/                # 用户界面
│       ├── notification.py      # 提醒对话框
│       ├── process_selector.py  # 进程选择器
│       └── chart_widget.py      # 图表组件
├── docs/                  # 文档
│   ├── README.md         # 完整功能说明
│   ├── 快速开始.md       # 5分钟上手指南
│   ├── 使用手册.md       # 详细使用教程
│   └── 项目总结.md       # 技术实现总结
├── data/                  # 数据存储（自动生成）
│   ├── settings.json     # 用户配置
│   └── time_records.db   # 使用记录数据库
├── run.py                # 启动脚本
├── requirements.txt      # 依赖清单
└── README.md            # 本文件
```

## 📖 文档

- 📘 [完整功能说明](docs/README.md) - 详细的功能介绍和使用说明
- 🚀 [快速开始指南](docs/快速开始.md) - 5分钟快速上手教程
- 📗 [使用手册](docs/使用手册.md) - 进阶使用技巧和常见问题
- 📙 [项目总结](docs/项目总结.md) - 技术实现和开发心得

## 🎯 典型使用场景

| 场景 | 配置建议 | 效果 |
|------|----------|------|
| 🎮 **控制游戏时间** | 添加游戏进程，设置每日2小时限制 | 防止过度沉迷，培养自控力 |
| 👀 **保护视力** | 启用每60分钟休息提醒 | 定时休息眼睛，预防近视加深 |
| 🌙 **防止熬夜** | 设置23:00-07:00禁用时段 | 在深夜使用时提醒，养成早睡习惯 |
| 📱 **减少刷手机** | 监控手机同步软件，限制使用时间 | 提高专注力，减少碎片化时间 |

## 🔧 技术栈

- **Python 3.8+** - 核心开发语言
- **PyQt5** - 跨平台GUI框架
- **psutil** - 系统和进程监控
- **SQLite** - 轻量级嵌入式数据库

## 📝 更新日志

### v2.0 (2025-10-18)
**重大更新 - 界面优化与功能增强**

- ✨ **新功能**
  - 智能进程选择器，一键添加监控程序
  - 定时休息提醒，保护视力健康
  - 禁用时段管理，防止熬夜使用
  - 图表统计，可视化展示使用趋势
  - 彩色进度条，直观显示使用状态

- 🎨 **界面优化**
  - 全新的现代化界面设计
  - 更友好的交互体验
  - 响应式布局优化

- 🏗️ **架构改进**
  - 模块化代码结构（src/core, src/ui）
  - 数据与代码分离（data/目录）
  - 文档规范化组织（docs/目录）

### v1.0 (2025-10-17)
**首个版本发布**

- ✅ 进程监控与时间统计
- ✅ 时间限制与超时提醒
- ✅ 系统托盘后台运行
- ✅ SQLite数据持久化

## 🤝 参与贡献

欢迎提交问题反馈和改进建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

## 💬 联系方式

如有问题或建议，欢迎：
- 提交 [Issue](https://github.com/yourusername/Alarm/issues)
- 发起 [Discussion](https://github.com/yourusername/Alarm/discussions)

## ⭐ Star History

如果这个项目对你有帮助，请给它一个 Star ⭐

---

<div align="center">

**Made with ❤️ for better time management**

[⬆ 回到顶部](#时间管理助手-screen-time-manager)

</div>
