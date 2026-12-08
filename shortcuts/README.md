# iPhone 一键签到领奖

当前签名文件为 [LostArkHelper-iPhone-v0.3.6.shortcut](releases/LostArkHelper-iPhone-v0.3.6.shortcut)，尚未上传 GitHub Release。这是 iPhone「快捷指令」使用的单个指令，运行过程直接访问官方活动接口，不依赖服务器、Windows 或其他快捷指令。使用 macOS 的 `shortcuts sign` 仅为生成苹果签名，不代表需要在 Mac 上运行。

## 使用

1. 在 iPhone 下载上方的 `.shortcut` 文件，使用「快捷指令」打开并添加。
2. 首次运行粘贴已登录、已选择角色的官方活动完整链接。缓存文件不存在或内容为空时均进入录入流程；仅在文件动作返回文件后才转换为文本，避免提前读取缺失文件的内容。指令自动解析登录和角色参数，不要求手工填写每个请求参数。参数名兼容大小写，如 `accType` / `acctype`；凭据值不会改写，同名参数值相同可合并，值冲突则拒绝。
3. 通过 QQ 官方登录有效性与账号身份校验后，链接保存在 `iCloud Drive/Shortcuts/lostark-local-link.txt`。允许系统提示的文件和网络访问权限；后续运行直接读取保存内容。
4. 指令查询今日签到状态，未签到则签到并查询确认；再查询任务，仅对最新状态为可领取的任务领取奖励，每次提交后再次查询确认。

活动链接包含登录凭据，不能分享。凭据过期或更换角色时，删除保存的 `lostark-local-link.txt`，重新运行并粘贴新的链接。任务未完成时会跳过。不要同时运行多份；提交后若报错或提示未确认，请先在官方 App 中核实结果。

## 任务覆盖与证据

本版白名单为任务 ID **1–13**，统一请求 `partnergettaskreward2612`，参数 `task_id=<任务 ID>&type=1`。

- 2612 期在官方 iPhone App 实测了每日签到，以及任务 1、3 领取。项目后端另已实测任务 4–6 领取，使用相同的接口和参数。
- 其余任务按当期任务列表和官方页面的单项领取规则接入，尚未逐项实领。实际执行前仍要求对应条目唯一且可领取；请求被拒绝或领取后状态无法确认，本次运行立即停止。
- v0.3.6 已签名并通过动作图模拟；官方 App 实测与快捷指令真机验收是两项不同的验证。

任务列表中的 `type` 是任务分类，不直接用作领取请求的 `type`；领取沿用已知接口的 `type=1`。未知 ID 不自动提交。

## 源码与重建

- `source/workflow.json`：不含真实凭据的完整动作图，是构建入口。动作内保留中文说明和 iPhone 类型适配。
- `build.py`：检查动作 UUID、输出引用、控制流，再生成二进制 plist；在 macOS 上调用苹果签名工具。
- `tests/test_workflow.py`：执行动作图的模拟器，覆盖所有 13 个任务、首次保存链接、重复任务、异常停止、未知任务跳过、签到解锁累计任务、每次领取前后查询等。
- `tools/add_login_validation.py`：将 QQ 登录校验插入保存和游戏请求之前，可重复运行。
- `tools/expand_task_catalog.py`：从现有完整领取块扩展任务目录，重新分配内部 UUID；可重复运行。`tools/history/` 仅保留历史修复脚本供理解演变过程，不能作为当前构建入口。

```sh
python3 -m unittest discover -s shortcuts/tests -v
python3 shortcuts/build.py
```

跨平台只生成未签名文件可使用 `python3 shortcuts/build.py --unsigned-only`。该文件不能冒充已签名的 iPhone 发布文件。

v0.3.6 已通过 32 项动作模拟测试并完成苹果签名。新版快捷指令尚未进行 iPhone 真机运行验收。
