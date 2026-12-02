---
title: "Git 是怎么工作的：内容寻址快照、分支切换与回退机制拆解"
date: 2026-12-02T09:56:00+08:00
summary: "基于 git 2.39.5 实测拆解 Git 底层架构：如何用四类不可变内容寻址对象与 41 字节分支指针维护多版本快照，靠子树哈希剪枝与反向三路合并实现零干扰切分支与精准回退，并在物理层通过反向增量包消除全量快照的体积膨胀。"
description: "拆解 Git 内容寻址对象存储（blob/tree/commit/tag）、.git/index 二进制暂存区结构、5 次提交 20 个底层对象的真实 Merkle DAG 实例、switch/checkout 与 revert/reset 的指针及文件变更差异，以及完整命令交互时序。"
tags: ["git", "architecture"]
---

Git 在每次提交时把整棵项目目录固化为内容寻址的 Merkle 有向无环图（Merkle DAG），用 41 字节的纯文本指针文件表达分支，并在后台通过反向增量包（Packfile）将历史旧版本压缩到最新快照之上。

这篇机制拆解写给日常用 Git 协作排障，或正在为研发工具、Agent 沙箱工作区设计多版本文件底座的工程师。文中出现的全部 SHA-1 哈希、`.git/objects` 解压字节流、`.git/index` 二进制槽位、目录树复用边以及 `packfile` 差分链体积，均在本机 `git 2.39.5`（Apple Git-154）环境下用固定时间戳实验仓实测采集。读完后，你可以分清四类底层对象与日常命令操作的三棵树（`HEAD` 提交树、`.git/index` 暂存区、磁盘工作区）职责边界，判断 `switch`（或 `checkout`）、`revert` 与 `reset` 在引用文件、暂存区和文件系统 `inode` 上的具体动作，并在误重置分支或游离 `HEAD` 丢提交时按迹找回数据。

## 一、为什么存全量快照却不会撑爆磁盘

Git 把逻辑视图与物理落盘拆成独立两层：逻辑对象层让每次提交都指向完整的目录树快照，彻底免去切分支时的历史补丁链重放；物理存储层则在未修改文件上靠内容哈希天然去重，在已修改文件上靠后台打包把旧版本压成指向最新版本的几字节差分指令。

早期集中式版本控制系统（如 RCS、CVS 以及 SVN 的 FSFS 历史链）围绕单文件差异补丁建模。检出某个分支或比较远隔千次提交的两个节点时，系统必须顺着历史差分链条逐段叠加计算，分支规模越大，跨分支切换与合并基线查找越慢。朴素的全量目录拷贝虽然能让检出退化为单次读取，却会让每次改一行代码都复制整仓文件，磁盘迅速耗尽。

Git 否掉单层方案，组合了内容寻址与反向增量打包两项机制：

1. **未改动文件与目录靠哈希值直接共享。** 只要文件内容一字节未变，算出的 20 字节二进制 SHA-1 摘要（转成十六进制文本为 40 位字符）就完全恒定，新提交的目录树直接引用旧对象哈希，不落盘任何新字节。
2. **已改动文件在打包期转为反向增量链。** 日常提交先快速写出 `zlib` 压缩的松散完整对象（Loose Object）；当执行 `git gc` 或推送网络包时，`pack-objects` 按对象类型、路径尾名哈希与文件大小滑动窗口配对，把最新版本保留为深度 0 的完整基准块，反过来把早期旧版本存为相对最新版的反向差分指令（Reverse Delta）。

我们在测试仓中创建一个 80 行（3054 字节）的 `engine.py`，分三次提交在文件末尾各追加一个函数，依次生成 `v1`（`a0f6674`，3054 字节）、`v2`（`1d93a81`，3087 字节）和 `v3`（`3fa24ee`，3120 字节）三个版本的 `blob` 对象。打包前 `.git/objects` 占 36 KB；执行 `git gc` 后降至 16 KB，用 `git verify-pack -v` 检查 `.idx` 索引得到如下真实布局：

```sh
$ git verify-pack -v .git/objects/pack/pack-*.idx | grep blob
# SHA-1                                    类型   原始/指令长  包内字节  偏移  深度  基准对象
3fa24ee72a7cb6bdd378b6d95a28b4e68e171c6a   blob   3120        652      400
a0f66747033ba8c796caee5a418c23c1e059fb3c   blob   7           18       1148  1     3fa24ee7...
1d93a813ca3df769c748ed5d97ce35d7365d3f2a   blob   7           18       1214  1     3fa24ee7...
```

最新版 `v3`（`3fa24ee`，原始长度 3120 字节）以 652 字节完整压缩块存放，差分深度为 0；更早的 `v1` 与 `v2` 在第三列显示的 `7` 代表未压缩的反向差分指令仅占 7 字节（即一条「从 `v3` 头部截取前 3054 或 3087 字节」的拷贝指令，经 `zlib` 压缩加包头后占 18 字节），双双挂在基准块 `v3` 上。99% 的日常操作（`clone`、`switch` 最新分支、读取当前 `HEAD`）直接命中深度 0 完整块，只有翻查陈年历史时才做有限步差分还原（默认深度上限 `--depth=50`）。

| 存储方案 | 逻辑模型 | 物理落盘形态 | 检出最新分支代价 | 新建分支空间开销 | 典型瓶颈 |
|---|---|---|---|---|---|
| 正向差异链（RCS / 早期 CVS） | 初始版本 + 逐版增删补丁 | 正向 Delta 链条 | 随提交轮数线性累加重放 | 按文件逐个打分支标记，O(文件数) | 分支越多越慢，跨分支合并极重 |
| 朴素全量目录拷贝 | 每版独立目录副本 | 重复落盘全部文件 | O(仓库文件数) 顺序读 | 复制整份目录树，O(仓库体积) | 改一行复制全仓，磁盘迅速膨胀 |
| Git 双层模型 | 每版指向完整 Merkle 目录树 | 松散 zlib 块 + 反向 Delta Packfile | 直接读 depth=0 基准块，未改子树跳过 | 写 41 字节分支文件，O(1) | 超大二进制文件无法有效算差分 |

## 二、整体架构：不可变对象库与可变工作边界分离

Git 本地仓库把所有落盘数据严格划进两个隔离区：只追加、永不原地修改的 `.git/objects` 内容寻址对象库，以及通过 `.lock` 临时文件加 POSIX `rename()` 原子替换更新的工作边界。日常文件流转围绕三棵树展开：宿主磁盘上的工作区（Working Tree）、充当待提交草稿的 `.git/index` 暂存区，以及 `HEAD` 所指提交对应的根 `tree` 快照。

{{< fig "diagrams/01-architecture.svg" "Git 本地仓库将可覆写的工作区、DIRC 二进制暂存区及 41 字节引用指针，与只追加不修改的四类内容寻址对象和反向增量包解耦" >}}

先看右半侧不可变对象库（Object Database，简称 ODB）。所有历史数据只由四种对象拼装而成，磁盘寻址键统一按 `SHA-1("<type> <content_byte_length>\0<raw_bytes>")` 计算，取 40 位十六进制哈希的前 2 位作子目录名、后 38 位作文件名。由于父目录哈希由子节点哈希递归算出（构成 Merkle 树），且新提交只能单向引用已落盘的旧提交（密码学哈希不可逆，无法构造自指环路），整座对象库天然形成有向无环图（Merkle DAG）：

1. **blob 只存纯文件字节，剥离文件名与权限。** 实测 7 字节的 `README.md`（内容 `# Calc\n`）拼上头部 `blob 7\0` 后共 14 字节，经 `zlib` 压缩落盘为 22 字节文件 `.git/objects/d6/4dc264...`。同一份内容无论复制成十个文件还是跨目录重命名，全库永远只有这一个 `blob`。
2. **tree 记录单层目录名、文件模式与子对象哈希。** 每个条目由八进制权限位（如普通文件 `100644`、可执行文件 `100755`、子目录 `040000`）、文件名以及 20 字节原始二进制 SHA-1 紧邻排列。子目录递归指向下级 `tree`，只要任一下属 `blob` 改动，哈希变化就会沿父目录一路向上冒泡到根 `tree`。
3. **commit 给根目录树盖上父节点指针与作者时间戳。** 一个 `commit` 文本体仅几百字节：指向唯一一个根 `tree` 哈希，携带 0 个（根提交）、1 个（常规提交）或 2 个以上（合并提交）`parent` 提交哈希，外加作者、提交者时间戳与提交说明。
4. **tag 为固定提交附加不可篡改的发布签名。** 轻量标签只是一个普通引用文件，而附注标签（`git tag -a`）在 ODB 中生成独立 `tag` 对象，固化目标 `commit` 哈希、打标人信息与可选 GPG 签名。

再看左半侧可变状态层。很多开发者困惑为什么要多出一层 `.git/index` 暂存区，直接从工作区生成 `commit` 看似更省事。实测拆开 353 字节的 `.git/index` 二进制文件可以看到，它承担了三项工作区与对象库都做不到的中枢任务：

1. **用 40 字节元数据缓存短路全仓哈希扫描。** `DIRC`（DirCache）12 字节文件头之后，每条跟踪文件都缓存了内核 `lstat()` 返回的 8 项元数据：`ctime`（8B）、`mtime`（8B）以及 `dev`、`ino`、`mode`、`uid`、`gid`、`size`（各 4B，合计 40B）。执行 `git status` 时先比对文件状态结构，元数据未变的文件直接跳过，免去在十万文件仓库里逐一读取全文重算 SHA-1。
2. **用四槽位暂存号（stage 0 到 3）承载合并冲突现场。** 正常暂存条目的 `stage` 标志位为 `0`；一旦合并或回退发生行级冲突，同一文件路径会在 `.git/index` 中同时展开出 `stage 1`（共同祖先 `base`）、`stage 2`（当前分支 `ours`）和 `stage 3`（引入方 `theirs`）三条记录，并禁止提交直到冲突清零。
3. **用尾部 TREE 扩展缓存未失效子目录哈希。** 执行 `git commit` 构造目录树时，未发生索引变更的子目录直接读取 `TREE` 扩展里预存的 20 字节 `tree` SHA-1，建树耗时只与本次改动涉及的目录深度成正比。

最下方的引用层（`.git/HEAD`、`refs/heads/*`、`logs/`）则是整套多版本大厦的轻量入口。创建一个新分支，物理动作只是在 `.git/refs/heads/` 下写入一个 41 字节文本文件（40 个十六进制字符加换行符 `\n`）。`.git/HEAD` 默认存放符号引用 `ref: refs/heads/main`，告诉 Git 下一次提交该推进哪根分支指针；而 `.git/logs/HEAD`（即 Reflog）在本地按行追加每次指针跳变前后的新旧 SHA-1，充当指针误改写后的本地后悔药。

## 三、具体数据与版本演进实例：20 个对象如何撑起双分支与回退

我们在空目录初始化 `demo` 实验仓，放入根文件 `README.md` 以及 `cmd/main.py`、`lib/math.py` 两个子目录文件（共 3 个文件、2 个子目录）。固定作者与时间戳连续执行初始化、主干迭代、拉出特性分支、主干改文档以及回退中间提交共 5 步操作后，5 次提交对应的 15 份逻辑文件快照与 10 个子目录视图，在 `.git/objects` 中实际只落盘了 20 个底层对象：

```sh
# 1. C1 (609753b)：初始化 README.md、cmd/main.py、lib/math.py 三个文件
# 2. C2 (e56f918)：在 main 上修改 lib/math.py，新增 sub(a, b) 函数
# 3. C3 (7f43dcf)：从 C1 切出独立分支 feat/cli，修改 cmd/main.py 支持命令行参数
# 4. C4 (c27e619)：切回 main，修改 README.md 补充运行命令说明
# 5. C5 (b457130)：在 main 上执行 git revert e56f918，单独撤销 C2 引入的 sub 函数
```

{{< fig "diagrams/02-merkle-dag-example.svg" "实测五次提交与双分支仓库的完整对象引用图：5 个提交、5 棵根树、4 棵子目录树与 6 个内容块通过跨版本共享哈希表达全部历史状态" >}}

对照上图核对 `.git/objects` 里的真实哈希指针，可以清楚看到多版本并存与空间复用的具体细节：

| 提交节点 | 所属分支演进 | 根树 SHA | `README.md` (blob) | `cmd/` 子树 (tree) | `lib/` 子树 (tree) | 本次新增对象数 |
|---|---|---|---|---|---|---|
| `C1` (`609753b`) | `main` 初始提交 | `a5a6cdd` | `d64dc26` (新建 7B) | `5c85228` (新建，含 `a65a4ae`) | `7a270c9` (新建，含 `4693ad3`) | 7（1 commit + 3 tree + 3 blob） |
| `C2` (`e56f918`) | `main` 新增 `sub` | `999b25d` | `d64dc26` (复用 C1) | `5c85228` (整棵复用 C1) | `8364119` (新建，含 `6cddd28`) | 4（1 commit + 2 tree + 1 blob） |
| `C3` (`7f43dcf`) | `feat/cli` 自分叉 C1 | `9f45c4e` | `d64dc26` (复用 C1) | `4544ad4` (新建，含 `f3ba21a`) | `7a270c9` (整棵复用 C1) | 4（1 commit + 2 tree + 1 blob） |
| `C4` (`c27e619`) | `main` 更新文档 | `3239d47` | `7bfdde4` (新建 34B) | `5c85228` (整棵复用 C1) | `8364119` (整棵复用 C2) | 3（1 commit + 1 tree + 1 blob） |
| `C5` (`b457130`) | `main` 回退 `C2` | `602878b` | `7bfdde4` (保留 C4) | `5c85228` (整棵复用 C1) | `7a270c9` (自动重连回 C1) | 2（仅 1 commit + 1 根 tree） |

这张实测账本揭示了三个关键现象：

1. **未改动子目录按整棵子树粒度跳过重算与存储。** 在 `C2` 修改 `lib/math.py` 时，`cmd/` 目录下哪怕有上千个文件，根树 `T2`（`999b25d`）也只是原样抄录 `cmd/` 子树的 20 字节哈希 `5c85228`，不遍历也不新建任何 `cmd/` 内部对象。
2. **独立分支只是同一对象池上分叉生长的指针。** 分支 `feat/cli` 上的 `C3`（`7f43dcf`）与主干 `C2` 共享同一个父提交 `C1`（`609753b`），各自只为自己改动的那条目录路径分配新节点，天然互不污染。
3. **内容回退会自动触发跨代哈希重连。** 注意表末 `C5`（撤销 `C2`）这一行：本次提交只新增了 2 个对象（提交 `b457130` 与根树 `602878b`），零新增 `blob`、零新增子目录 `tree`。因为撤销 `sub` 函数后，`lib/math.py` 的字节内容恢复成 `def add(a, b)...`，算出的 SHA-1 精确落回 `4693ad3`，连带 `lib/` 子树哈希也精确落回 `C1` 时已存在于磁盘上的 `7a270c9`，根树 `T5` 直接挂回旧地址即可。

## 四、为什么能自由切去独立分支或回退任意历史节点

Git 能够低开销切换分支与回退版本，靠的是把切换当前观察视角（`switch` / `checkout`）、在链尾追加反向抵消提交（`revert`）与回拨当前分支指针（`reset`）拆成三种边界分明的指针和目录树运算。

{{< fig "diagrams/03-revert-vs-reset-checkout.svg" "以同一历史状态为起点，对比 switch 切换 HEAD 符号引用、revert 反向三路合并追加 C5，以及 reset 倒退分支指针并悬空旧节点的三条路径差异" >}}

### 4.1 切分支：树哈希剪枝与脏文件预检

当我们站在 `main` 的 `C5`（`b457130`）执行 `git switch feat/cli`（或旧写法 `git checkout feat/cli`）切向 `C3`（`7f43dcf`）时，底层核心函数 `unpack_trees(T_HEAD, Index, T_target)` 直接在内存中对三棵树做同步比对扫描，免去清空目录与全量解压：

1. **相同子树哈希在 O(1) 时间内整棵剪枝。** 比对 `T5`（`602878b`）与 `T3`（`9f45c4e`）时，两棵根树下的 `lib/` 条目均指向 `7a270c9`。Git 立即跳过整个 `lib/` 目录。我们在切分支前后读取文件系统 `stat()` 验证：`README.md` 与 `cmd/main.py` 因替换内容换了新文件索引节点（`inode`），而 `lib/math.py` 的 `inode`（`18749606`）与纳秒级修改时间 `mtime_ns`（`1796143515156167302`）分毫不差，期间未发生任何磁盘写调用。
2. **本地未提交脏改动在写盘前原子拦截。** 若工作区里的 `cmd/main.py` 有尚未提交的本地修改，而 `T5` 与 `T3` 在该路径上的 `blob` 哈希不同（`a65a4ae` 对比 `f3ba21a`），`unpack_trees` 在预检阶段直接报错中止（`Your local changes to the following files would be overwritten by checkout`），工作区与 `.git/index` 保持原状。反过来，若未提交修改恰好落在两分支哈希一致的 `lib/math.py` 上，Git 会安全携带这份本地修改切过去。
3. **切分支与游离检出只差 `.git/HEAD` 的写入格式。** 切向具名分支时，`.git/HEAD` 写入符号引用 `ref: refs/heads/feat/cli`；若直接检出历史提交 `git switch --detach 609753b`（检出 `C1`），`.git/HEAD` 直接写入 40 位裸哈希 `609753b471...`，进入游离 `HEAD`（Detached HEAD）态。此时所有既有分支指针原地不动，你可以在任意历史快照上编译、跑单测甚至临时提交；一旦切回分支，游离态下未挂分支名的临时提交才会脱离分支可达集。

### 4.2 回退版本：Revert 用反向三路合并替代快照回拷

再看一个常见疑问：既然 `C4` 在 `C2` 之后又修改了 `README.md`，为什么在 `C4` 上执行 `git revert C2`（`e56f918`），既能精准剔除 `C2` 写的 `sub` 函数，又不会把 `C4` 后补的 `README.md` 说明冲掉？

标准正向三路合并（3-Way Merge）会同时读取共同祖先 `base` 与两个分支顶端 `ours`、`theirs` 的目录树，遵循「仅一侧改动则自动采纳，两侧同改同一行则标记冲突」的归并规则。`git revert` 直接复用这套合并引擎（Reverse 3-Way Merge），将三个输入角色调转方向以替代粗暴回拷旧快照：

1. **合并基线（merge base）设为被撤销提交本身 `C2`（`T2`）。** 普通合并以两分支最近公共祖先为 `base`，而 `revert C2` 把 `C2` 当作变化起点。
2. **对方目标（theirs）设为被撤销提交的父节点 `C1`（`T1`）。** 从 `base (T2)` 走向 `theirs (T1)` 的树间差异，恰好就是「把 `C2` 所做修改反向抹除」的精确逆操作（删除 `lib/math.py` 里的 `sub` 函数，其余路径无变化）。
3. **我方当前态（ours）设为当前分支顶端 `C4`（`T4`）。** 合并引擎把 `T2 -> T1` 的逆向改动叠加到 `T4` 上：`README.md` 在 `T2 -> T1` 间未变而在 `T2 -> T4` 间改成了 `7bfdde4`，单边改动自动保留 `7bfdde4`；`lib/` 在 `T2 -> T4` 间未变而在 `T2 -> T1` 间退回 `7a270c9`，单边改动自动采纳 `7a270c9`。最终生成新根树 `T5`（`602878b`）与新提交 `C5`（`parent = C4`），将 `refs/heads/main` 向前推进一格。如果后续提交 `C4` 也改了 `sub` 函数同一行，三路合并就会把 `base/ours/theirs` 写入 `.git/index` 的 `stage 1/2/3`，交由开发者手动裁决后再执行 `git revert --continue`。

下面的主干伪代码浓缩了 `switch` 树剪枝检出与 `revert` 反向三路合并的核心不变式：

```text
# 1. 检出分支或历史节点：unpack_trees 三路扫描（仅触碰哈希变化且无冲突的路径）
def switch_target(HEAD_tree, index, target, detach=False):
    target_sha = resolve_commit_sha(target)
    target_tree = read_commit(target_sha).tree
    for entry in walk_entries(HEAD_tree, index, target_tree):
        if entry.head_sha == entry.target_sha:
            skip_entire_subtree(entry)                # 子树哈希相等，O(1) 剪枝，保留磁盘 inode
        elif is_worktree_dirty(entry, index):
            abort("uncommitted changes would be overwritten")  # 写盘前拦截，保证原子失败
        else:
            stage_write(entry, entry.target_sha)
    flush_worktree_and_index_lock(stage_queue)
    atomic_write(".git/HEAD", target_sha if detach else f"ref: refs/heads/{target}")

# 2. 回退中间提交：以 target 为 base、target.parent 为 theirs 做反向三路合并
def revert_commit(target_commit, current_head):
    merged_index = merge_trees_3way(
        base   = target_commit.tree,                  # 起点：被撤销提交 C2 (T2)
        ours   = current_head.tree,                   # 我方：当前分支顶端 C4 (T4)
        theirs = target_commit.first_parent.tree      # 对方：回退目标父节点 C1 (T1)
    )
    if merged_index.has_unmerged_stages():            # 双边同改一行，写入 stage 1/2/3 等待人工裁决
        write_index_lock(merged_index); return PAUSED_FOR_CONFLICT
    new_commit = write_commit(tree=write_tree(merged_index), parent=current_head)
    cas_advance_branch_lock(expected_old=current_head, new_val=new_commit)
```

这段伪代码揭示了两条边界条件：第一，`switch_target` 先跑完全部冲突预检才刷盘和改写 `HEAD`（具名分支写 `ref:` 符号引用，`--detach` 写裸哈希），中途失败不会留下半新半旧的混合工作区；第二，`revert_commit` 最后通过持 `.lock` 锁文件比对旧哈希的比较并交换（CAS）原语把当前分支往后推新节点，不触碰任何历史 `commit` 哈希，因此已推送到远端的公共分支只能用 `revert` 回退，而把分支指针直接往回拨的 `reset` 只适合整理尚未公开的本地私有提交。

| 命令形式 | `.git/HEAD` 变化 | 当前分支指针 (`refs/heads/*`) | `.git/index` 暂存区 | 工作区磁盘文件 | 是否新增 Commit | 已推送公共分支可用性 |
|---|---|---|---|---|---|---|
| `git switch <branch>` | 改为指向目标分支 | 两根分支指针均不动 | 刷成目标分支根树 | 仅重写 SHA 差异文件 | 否 | 安全（只改本地检出） |
| `git switch --detach <sha>` | 裸写 40 位目标 SHA | 所有分支指针均不动 | 刷成目标提交根树 | 仅重写 SHA 差异文件 | 否 | 安全（只读历史快照） |
| `git revert <sha>` | 保持指向当前分支 | 向前推进到新建提交 | 刷成反向合并结果树 | 更新被撤销改动涉及文件 | 是（追加逆提交） | 安全（标准公共回滚手段） |
| `git reset --soft <sha>` | 保持指向当前分支 | 倒退至目标旧提交 | 保持原状（原改动变已暂存） | 保持原状 | 否（悬空旧链） | 禁用（需强推改写远端） |
| `git reset --hard <sha>` | 保持指向当前分支 | 倒退至目标旧提交 | 强制重置为目标旧树 | 强制覆写已跟踪文件 | 否（悬空旧链） | 严禁（丢未提交改动且改历史） |

## 五、端到端交互时序：暂存提交、切分支与回退的加锁顺序

将工作区、`.git/index`、`.git/objects` 与引用层串到同一时间轴上，Git 所有写路径都遵守同一条崩溃恢复铁律：先向对象库写完不可变数据块并刷盘，最后一步才通过创建同目录 `.lock` 临时文件再调用系统 `rename()` 原子替换指针文件。

{{< fig "diagrams/04-interaction-sequence.svg" "Git CLI 在暂存提交、分支检出与反向回退三类操作中跨越工作区、DIRC 暂存区、ODB 对象库与引用文件的分步同步时序" >}}

沿着时序图的十二个同步步骤核对，即便进程在任意一步被断电或 `SIGKILL` 终止，仓库也不会陷入元数据损坏：

1. **暂存与提交阶段（图 4 步骤 1 至 5）先落对象后推引用。** `git add` 先调 `lstat()` 读取工作区变更文件（步骤 1），算哈希并向 `.git/objects` 落盘压缩 `blob`（步骤 2），随后写 `.git/index.lock` 更新 20 字节哈希与 `stat` 缓存并原子替换 `.git/index`（步骤 3）。`git commit` 扫描 `DIRC` 与 `TREE` 缓存（步骤 4a），自底向上写出新 `tree` 与带 `parent` 的新 `commit`（步骤 4b），直到最后一步才持 `main.lock` 校验旧 SHA 未变后推进 41 字节分支文件并追加 `.git/logs/HEAD`（步骤 5）。若在步骤 4b 崩溃，分支指针仍完好停在旧提交，多出来的孤儿对象后续由 `git gc` 清理即可。
2. **跨分支检出阶段（图 4 步骤 6 至 9）先拦冲突再换锚点。** `git switch feat/cli` 先从 `refs/heads/feat/cli` 解析出目标提交 `C3`（步骤 6），在内存中跑完 `unpack_trees` 子树剪枝与脏文件冲突守卫检查（步骤 7）；确认无冲突后才将差异 `blob` 写入工作区并同步刷新 `.git/index`（步骤 8），最后通过 `HEAD.lock` 原子切换符号引用并记录切分支日志（步骤 9）。
3. **反向回退阶段（图 4 步骤 10 至 12）在暂存区内存完成三路归并。** `git revert` 从对象库加载 `base=C2(T2)`、`ours=HEAD(T4)`、`theirs=C1(T1)` 三棵目录树（步骤 10），在内存中执行反向三路合并（步骤 11）。有冲突时将三方版本写入 `index` 的 `stage 1/2/3` 并落盘 `.git/REVERT_HEAD` 暂停等待人工处理；无冲突时直接更新工作区 `lib/math.py`（步骤 12a）、向对象库写入 `T5` 与 `C5`（步骤 12b），最后通过 CAS 将 `main` 分支从 `C4` 前推至 `C5`（步骤 12c）。

## 六、工程取舍与排障指南：体积失控与误操作急救

内容寻址快照加轻量指针的设计在面对超大二进制资产、十万级文件单体仓库（Monorepo）以及人为误重置时，有明确的性能边界与标准排障路径。

### 6.1 架构取舍边界

1. **大体积二进制资产会击穿反向增量压缩。** 视频、PSD、模型权重或加密压缩包改一个字节就会导致全局字节流洗牌，`pack-objects` 算不出有效反向差分，每次微调都在包内留下整份百兆级新 `blob`，拖慢全员 `clone`。这类资产应交由 Git LFS 管理，在 Git `tree` 中只存百余字节的 SHA-256 指针文本，把真实二进制流剥离到外部对象存储按需拉取。
2. **十万文件级单体仓库需要裁剪树遍历与全量克隆范围。** 仓库历史突破百万次提交、单棵根树突破十万文件后，全量拉取历史对象与逐目录扫描 `stat()` 会成为瓶颈。工程上通常组合三项内建加速：客户端开启部分克隆（`git clone --filter=blob:none`，按需懒加载历史 `blob`）、启用稀疏检出（`git sparse-checkout` 锥形模式，只把当前业务子目录展开到工作区），以及开启后台文件系统监听守护进程（`core.fsmonitor=true`）与预计算提交图索引（`commit-graph`），把 `status` 与 `log` 压回数十毫秒级。

### 6.2 常见故障排查与恢复路径

遇到仓库锁死、游离 `HEAD` 切走后找不到代码，或者手滑执行了 `git reset --hard` 时，按以下顺序排查可在数分钟内恢复：

1. **报错 `index.lock: File exists` 时先查残留进程再删锁文件。** 该报错说明上一次 Git 进程在持有原子锁期间异常退出（如编辑器后台 `git status` 超时被杀）。先运行 `ps aux | grep git` 确认没有正在写入的活跃 Git 进程，再执行 `rm -f .git/index.lock` 即可解除阻塞，切勿在后台打包或合并尚未退出时强删锁文件。
2. **误执行 `git reset --hard` 或游离 `HEAD` 丢提交时第一时间查 Reflog。** 因为 `.git/objects` 只追加不覆写，只要改动曾经执行过 `git commit`，提交节点与目录树就还在本地磁盘上。在默认 30 天不可达过期窗口（`gc.reflogExpireUnreachable=30.days`）与 14 天孤儿对象清理窗口（`gc.pruneExpire=2.weeks`）之内，执行 `git reflog --date=iso` 找到误操作前一刻的提交哈希（如 `c27e619`），再运行 `git branch rescue c27e619` 或 `git reset --hard c27e619` 即可在 10 秒内原样救回。
3. **仅 `git add` 过但未 `commit` 就被硬重置时用 `fsck` 扫描悬空块。** 若改动只进过暂存区尚未生成 `commit`，Reflog 中不会留记录，但执行 `git add` 时已落入 `.git/objects` 的松散 `blob` 仍在磁盘上。直接运行 `git fsck --lost-found`，Git 会把所有无引用的悬空 `blob` 解压导出到 `.git/lost-found/other/` 目录，按最近修改时间筛查文件内容即可找回代码。
