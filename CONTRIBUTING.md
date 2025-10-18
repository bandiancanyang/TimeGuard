# 贡献指南

感谢你对时间管理助手项目的关注！我们欢迎各种形式的贡献。

## 🚀 如何贡献

### 报告问题

如果你发现了 bug 或有功能建议：

1. 检查 [Issues](https://github.com/yourusername/Alarm/issues) 是否已有相关问题
2. 如果没有，创建一个新 Issue
3. 清楚描述问题或建议：
   - Bug：复现步骤、预期行为、实际行为、环境信息
   - 功能建议：使用场景、预期效果、实现思路

### 提交代码

1. **Fork 项目**
   ```bash
   # 点击 GitHub 页面右上角的 Fork 按钮
   ```

2. **克隆到本地**
   ```bash
   git clone https://github.com/your-username/Alarm.git
   cd Alarm
   ```

3. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/your-bug-fix
   ```

4. **进行开发**
   - 保持代码风格一致
   - 添加必要的注释
   - 确保功能正常工作

5. **测试你的更改**
   ```bash
   python run.py
   # 测试所有相关功能
   ```

6. **提交更改**
   ```bash
   git add .
   git commit -m "feat: 添加某某功能"
   # 或
   git commit -m "fix: 修复某某问题"
   ```

7. **推送到 GitHub**
   ```bash
   git push origin feature/your-feature-name
   ```

8. **创建 Pull Request**
   - 在 GitHub 上打开你的 Fork
   - 点击 "New Pull Request"
   - 填写 PR 描述，说明你的更改

## 📝 代码规范

### Python 代码风格

- 遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 规范
- 使用 4 个空格缩进（不使用 Tab）
- 函数和变量使用小写加下划线命名：`my_function`
- 类名使用大驼峰命名：`MyClass`
- 常量使用大写加下划线：`MAX_VALUE`

### 注释规范

```python
def example_function(param1, param2):
    """
    函数功能简述
    
    参数:
        param1: 参数1说明
        param2: 参数2说明
    
    返回:
        返回值说明
    """
    pass
```

### 提交信息规范

使用语义化的提交信息：

- `feat: 新功能`
- `fix: 修复问题`
- `docs: 文档更新`
- `style: 代码格式调整`
- `refactor: 代码重构`
- `test: 测试相关`
- `chore: 构建/工具链相关`

示例：
```
feat: 添加深色主题支持
fix: 修复进程监控在某些情况下失效的问题
docs: 更新快速开始指南
```

## 🏗️ 项目结构

```
Alarm/
├── src/                    # 源代码
│   ├── core/              # 核心功能模块
│   │   ├── config.py      # 配置管理
│   │   ├── database.py    # 数据库操作
│   │   └── monitor.py     # 进程监控
│   ├── ui/                # 界面组件
│   │   ├── notification.py      # 通知对话框
│   │   ├── process_selector.py  # 进程选择器
│   │   └── chart_widget.py      # 图表组件
│   └── main.py            # 主程序入口
├── docs/                  # 文档
├── data/                  # 数据存储（自动生成）
└── tests/                 # 测试文件（待添加）
```

## 🧪 开发建议

### 本地开发环境

1. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```

2. 运行程序
   ```bash
   python run.py
   ```

3. 调试模式
   - 在代码中添加 `print()` 或使用 PyCharm/VSCode 调试器
   - 查看 `data/` 目录下的配置和数据库文件

### 常见开发任务

#### 添加新的配置项

1. 在 `src/core/config.py` 的 `default_config` 中添加默认值
2. 在 `src/main.py` 的设置页面添加 UI 控件
3. 更新 `load_settings()` 和 `save_settings()` 方法

#### 添加新的提醒类型

1. 在 `src/ui/notification.py` 中添加新的提醒方法
2. 在 `src/main.py` 中调用新的提醒

#### 修改数据库结构

⚠️ 注意：修改数据库结构需要处理数据迁移！

1. 在 `src/core/database.py` 中更新表结构
2. 添加数据迁移逻辑
3. 测试现有数据不会丢失

## 📋 待开发功能

欢迎认领以下功能：

- [ ] 支持多语言（英文、中文等）
- [ ] 导出使用报告（PDF/Excel）
- [ ] 更多图表类型（饼图、折线图）
- [ ] 云端数据同步
- [ ] 移动端配套应用
- [ ] 深色主题
- [ ] 自定义提醒音
- [ ] 番茄工作法集成
- [ ] 网站监控（浏览器插件）

## ❓ 需要帮助？

- 📖 阅读 [使用手册](docs/使用手册.md)
- 💬 在 [Discussions](https://github.com/yourusername/Alarm/discussions) 提问
- 🐛 查看 [已知问题](https://github.com/yourusername/Alarm/issues)

## 🙏 感谢

感谢所有为这个项目做出贡献的开发者！

---

再次感谢你的贡献！让我们一起打造更好的时间管理工具 🚀
