# 下次发 Casbin，先查上次出过的错

[复制 12 库执行表](casbin-core-next-release.csv) · [12 库复盘](casbin-core-batch.md) · [可复制的逐库记录](../release-readiness-record.md#batch-publication-and-closeout) · [通用流程](../release-preparation.md#run-a-release-across-several-repositories)

**先模拟老用户升级，再决定这次用什么包名。** 上轮四库到投票之后才解决更名带来的升级问题。为保留原安装方式，四库各升了补丁版本，合计六个 PR，逐库重走项目和 IPMC 两轮投票。下轮准备 PR 时就能发现这个问题。

拿到发版任务后，复制 CSV 到本轮的工作目录。先选库，再查询最新正式包。表里只预填历史版本、坐标和消费验证提示。新增项目另起行，第二个发布渠道也另起行。版本、投票、审批和验收结果必须用本轮证据填写。每次恢复先读实际目标和运行队列，旧记录里的“待上传”可能早已完成。

## 先查六件事，再对外操作

把下面这段交给接手的 Agent。每次从新任务或中断处恢复都适用。

> 先读仓库规则和本轮交接表。逐库报告：原用户怎么升级、谁有发布权限、要发布哪些字节、两轮投票批准的是哪个修订、目标站点已有哪个版本、谁负责发公告。缺证据标待核，附下一步命令和负责人。可以并行完成的只读检查一起做。不要继承上轮授权，不要重复上传、重发邮件或删除旧版本。

**示例：PyCasbin 的预演能发现什么？** 在没有用户配置的隔离环境里，从 PyPI 安装当前正式版 pycasbin。保留这个环境，使用候选 wheel 执行升级。核对发行名、导入模块实际路径和授权结果。另建环境从 sdist 安装，执行同一组测试。下面仅做本地核对，在安装好待验收版本的环境中运行。

~~~python
from importlib.metadata import distribution, packages_distributions
from pathlib import Path
import casbin

dist = distribution("pycasbin")
providers = packages_distributions().get("casbin", [])
print(dist.version, casbin.__file__, providers)
assert sorted(name.lower() for name in providers) == ["pycasbin"]
assert Path(casbin.__file__).resolve() == Path(dist.locate_file("casbin/__init__.py")).resolve()
~~~

还要把输出版本与本轮表里的精确目标比对，跑允许和拒绝用例。只看 import 成功会漏掉两个发行包写入同一目录的情况。这个检查不验证上传身份。

## 冻结 RC 前，请发布经理回答四个问题

| 要问什么 | 怎么查 | 什么时候停下 |
| --- | --- | --- |
| 用户能按原路径升级吗？ | 用公开旧版本建消费者，再装合并提交打出的候选包。对照发行名、导入名、安装路径、锁文件及实包清单。分别测升级和干净安装 | 用户须换安装命令、同一模块会被两份发行包覆盖，或依赖会装入两份核心库时，先解决兼容性和命名决策 |
| 谁能传到已有包？ | 分别核包所有者、合并与 CI 放行权限、工作流文件名、触发 ref、environment、签名和上传权限。一次列齐管理员要确认的字段，凭据只在平台上处理 | 只跑过跳过上传的试跑时，上传权限仍记待确认。先找原包管理员，不能因缺权限临时换名 |
| 这份源码能独立接受评审吗？ | 从实际合并提交解包构建，核来源、许可头、NOTICE、免责声明、密钥和生成物。按当前候选复核已知问题，私有材料留在受控位置 | 不能解释的来源、缺失的必需材料和阻断项先解决。准备 PR 的检查范围和整个 RC 的验收分开记录 |
| 哪个动作会让用户看到版本？ | 检查正式 Tag、GitHub Release、注册表、ATR 自动提交与待发邮件的关系，标出谁执行哪一步 | 先核实上游版本、投票结果和实际授权。推 Go 标签可能立即让代理取到新版本 |

## 出问题后，先决定从哪一步恢复

下面的处理依据是这次遇到的实际故障。再次采用前先读目标仓库当前的工作流和项目规则。

| 看到什么 | 先做什么 | 恢复条件 |
| --- | --- | --- |
| 公共投票里有人只评了部分库 | 按版本、RC、签名原件和评审人资格逐项核票。共用线程时明确每个动议，歧义先澄清 | 撤销的动议重新计票。上次十个候选保留原 RC1 重新开票，C++ 和 .NET 改了源码，各自重建 RC2。独立项目按各自结果推进 |
| 投票后发现包名需要改 | 查获批源码中的清单、已发布源码及标签，暂停受影响渠道，保留获批文件 | 变更候选须按规则重做、重新审批。已经正式发布的版本另起新版本。禁止在上传阶段改清单或移动正式标签 |
| Windows 生成的摘要在 Linux 校验失败 | 暂存前在 Linux 跑 `sha512sum -c`，检查 LF、BOM 和文件名，独立验签。检查签名与源码的实际字节 | 本轮 C++ 和 .NET 有评审确认的换行处置。以后候选一旦改变，按 IRA 规则重新准备 RC，不能据此自行改件 |
| 工作流失败或超时 | 先查精确版本、进行中的任务、上传回执和公开摘要。定位失败是在构建、鉴权、上传还是同步 | 已上架且一致，只补后续步骤。未上架才修失败环节。内容冲突立即停。分别记录工作流提交和投票源码提交 |
| npm 还未请求注册表就失败 | 解压到正式目录结构重跑。上次 Node 读到了父目录 lint 配置，JS 的裸路径被解析成 Git 仓库 | 指定包内配置和 `./package.tgz`，核打包摘要。在正式作业目录重演 dry-run，再检查上传权限 |
| PyPI 找不到 Trusted Publisher，或 Hex 试跑通过但没上传 | 在原包逐项核发布者与工作流的组织、仓库、YAML 文件名、环境、OIDC 权限、允许的分支与标签。账号激活和项目 Owner 分别核查 | PyPI 当时复用了已审 wheel 和 sdist。Hex 当时只允许首次尝试上传，须另开正式运行。下次先读现行限制和目标版本 |
| NuGet 返回 403，或 LuaRocks 上传前退出 | NuGet 先看服务端错误说明。本次密钥到期。LuaRocks 在调用 API 前缺 JSON，补依赖后还发现重打包 | NuGet 复用验收包，区分仓库加签和包内有效载荷。Lua 固定经验证的工具，核 rockspec、src.rock 和内层源码 |
| SVN 已有文件，ATR 还显示 `release_preview` | 逐库查看 Finish 的正式修订、下载同步和公告队列。第三方分发记录为空时另外查包仓库 | 文件匹配就跳过再提交。提交 Announce 会发信。先决定由 ATR 逐库发还是外部合发，确认怎样避免重复发信再操作 |
| 邮件发了还没看见归档 | 查待发任务、已发送、审核通知、退信及 UTC 上下月，按版本和 Message-ID 对账 | 上次两份列表各收齐五封，覆盖八库合发和四库单发。先排除延迟、重复与线程问题，再决定是否需要授权重发 |

## 下一批按库复测

以下版本是历史基线。旧候选也可能已留下正式标签或源包，续跑时先从注册表核对最终交付。C++ 和 Editor 上轮仅交付源码。

| 库 | 上轮最终版 | 上轮渠道与坐标 | 下次要亲自验什么 |
| --- | --- | --- | --- |
| [Go Casbin](https://github.com/apache/casbin) | 3.12.0 | Go Proxy · github.com/casbin/casbin/v3 | 代理版本和来源 SHA、正式标签触发、干净模块授权测试，先复核求值依赖 |
| [Govaluate](https://github.com/apache/casbin-govaluate) | 1.11.0 | Go Proxy · github.com/casbin/govaluate | 核伪版本来源与正式标签，跑最低支持 Go，验证上层使用的实际提交 |
| [JCasbin](https://github.com/apache/casbin-jcasbin) | 2.0.0 | Maven Central · org.apache.casbin:jcasbin | 主包、sources、Javadoc、POM 与已关闭的 staging 比对，旧用户 matcher 和扩展函数回归 |
| [Casbin Rust](https://github.com/apache/casbin-rs) | 3.0.0 | crates.io · casbin | 核 crate 的 Cargo 元数据、许可证、README 与下载摘要，隔离消费者编译 |
| [Casbin.NET](https://github.com/apache/casbin-Casbin.NET) | 2.21.4 | NuGet · Casbin.NET | 核签名及有效载荷，用新缓存还原实包，跑授权测试，提前核密钥有效期 |
| [Casbin C++](https://github.com/apache/casbin-cpp) | 1.68.0 | 仅源码 · 不适用 | 核 tar、签名和 SHA-512，解包编译、迭代器回归，先确认本轮是否承诺其他渠道 |
| [Casbin Editor](https://github.com/apache/casbin-editor) | 1.101.0 | 仅源码 · 不适用 | 核归档范围、干净构建、生产打包及浏览器检查，另核当前公开核心依赖 |
| [Lua Casbin](https://github.com/apache/casbin-lua-casbin) | 1.47.0 | LuaRocks · casbin 1.47.0-1 | 确认工具版本、JSON 和权限，比较 rockspec、src.rock、内含源码，空目录安装回归 |
| [Node-Casbin](https://github.com/apache/casbin-node-casbin) | 5.52.1 | npm · casbin | CJS 与 ESM 实装、升级及允许拒绝，上传路径前缀 ./，核 dist-tag |
| [Casbin.js](https://github.com/apache/casbin-casbin.js) | 1.3.1 | npm · casbin.js | 校验打包清单、浏览器构建、真实依赖版本和旧用户升级 |
| [PyCasbin](https://github.com/apache/casbin-pycasbin) | 2.9.1 | PyPI · pycasbin | 发行名与 import casbin 分开核，下载 wheel 和 sdist，干净环境测允许和拒绝 |
| [Casbin Elixir](https://github.com/apache/casbin-ex) | 1.14.1 | Hex · casbin | 核包版本和 OTP 应用 :casbin，SHA-256、Mix 实装和编译，复核首次运行限制 |

## 留给下一版的回归

- **Java**。JCasbin 2.0.0 的 Javadoc 包仍有 stylesheet.css 引用 resources/fonts/dejavu.css 而归档缺件。用项目支持的 JDK 验证修复。复核新归档内的每个本地资源引用，确认文件已包含或失效引用已移除。
- **发布权限**。上轮 PyPI、Hex 成功上传后仍要单独核 GitHub 环境保护。核对允许的分支与 Tag、发布作业条件、审批规则和最小权限。把需要管理员处理的项一起交接。
- **源码检查**。逐项复核 Rust 的许可头与 README、Lua 的 NOTICE、Node 包的许可标注、JS 的根目录配置及孵化声明。检查已关闭的修复 PR 是否真的进入当前主线。把项目后续工作与公告完成分开追踪。
- **目录清理**。上轮仅清理确认过的 10 个 RC 目录。下轮逐路径比对 SVN 基线、归档和现行网页，先确认维护范围和删除授权。其他维护线、早期候选、仍有用户依赖的旧包名单列。

## 交接示例

> PyPI 的试跑已生成包，上传时没有匹配发布者。请项目所有者核对原包的仓库、工作流文件名和环境。确认后，我会查目标版本是否已出现，再决定能否复用原产物。其他库继续验收。

每个待办填负责人、当前可验证的事实和下一步。一个版本有多个渠道就分别记录成功或失败。公告覆盖按版本计数。归档延迟时先保留提交凭据，等实际归档回读后再结束交接。

历史公告归档：[announce@](https://lists.apache.org/api/mbox.lua?list=announce@apache.org&d=2026-12) · [dev@](https://lists.apache.org/api/mbox.lua?list=dev@casbin.apache.org&d=2026-12) · [ATR 收尾说明](https://releases.apache.org/docs/finish-phase) · [ASF 发布政策](https://www.apache.org/legal/release-policy.html)
