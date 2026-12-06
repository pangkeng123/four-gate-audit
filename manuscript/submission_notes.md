# Statistical Science — Short Communications 投稿说明

> 配套稿件：`StatisticalScience_SC_投稿稿.md`（英文成稿）
> 配套图：`data/SC_figure1_penetration.pdf`、`data/SC_figure2_split_vs_replication.pdf`、`data/SC_figure3_calibration.pdf`（三张均已转矢量 PDF；SVG 源文件保留）
> 日期：2026-12-05 · 两步走第一步

---

## 1. 篇幅核算

- 英文正文含摘要及三条图注：**2,478 词**；参考文献 309 词；**合计 2,787 词**。
- 2 张表 + 3 张图（穿透路径、E1 散点、E2 校准）。Statistical Science 为双栏排版，约 **6–7 页**（含图表、参考文献），距 10 页上限仍有余量，可容纳审稿人要求的技术附录或额外稳健性图。
- **三张图的 PDF 均已生成**：`data/SC_figure1_penetration.pdf`（2.7 KB，585×325 pt = 206×115 mm）、`data/SC_figure2_split_vs_replication.pdf`（87 KB，585×487.5 pt = 206×172 mm）、`data/SC_figure3_calibration.pdf`（3.8 KB，585×337.5 pt = 206×119 mm）。均为矢量（0 张位图、文字可选中），已逐页渲染检查排版。

## 2. 与 v2 大纲的关键差异（SC 口径改写）

| 项目 | 论文大纲 v2 | 本次 SC 稿 |
|---|---|---|
| 主线 | 四关框架 + 七组证据 | **假信号穿透前三关甚至独立复制，只有 G4 拦得住** |
| 案例 | 彩票 / 黎曼 / 四轮 PRNG 全部展开 | 压缩为 §6 一段（227,294 地址），明确"controlled experiments carry the argument" |
| 相关工作 | 7 小节 | 引言 2 段带过，不设独立章节 |
| 图表 | 8 张 | 2 表 + 3 图（穿透路径 / E1 散点 / E2 校准） |
| G2 | 改名 + 定位 | 加英文定性句，明确"not an independent replication" |
| G3 | V_norm 判据 | 保留，并主动声明与 G1 同为 chi² 单调变换 |
| 篇幅 | 不限 | 10 页内 |

**为什么这样改**：SC 的 scope 原文收"指出广泛使用程序缺陷的简短模拟实验"，screening committee 首先看思想性与广泛可读性。把"框架"退到第二位、把穿透性实证提到摘要第一句，是命中该栏目的关键。

## 3. 投稿系统操作要点

1. **必须显式声明投 Short Communications**。官网原文：*"Authors wishing to target 'Short Communications' should indicate that they want a submitted paper to be considered for the platform since a short paper does not automatically qualify as a short communication."* 短稿**不会自动**进入该通道——在 cover letter 第一句和投稿系统备注栏都写明。
2. **投稿系统**：IMS EJMS，`https://www.e-publications.org/ims/submission/`，注册后提交 PDF。
3. **排版**：用 `imsart` LaTeX 类（IMS 模板），双栏。当前 Markdown 稿需转 LaTeX；图表单独上传。Figure 2/3 直接用现成 PDF；Figure 1 的 SVG 需转 PDF（Inkscape 或 `cairosvg`）。双栏插入时建议 `\includegraphics[width=\columnwidth]{...}`，三图均可缩到单栏宽仍可读。
4. **审稿周期提示**：第三方数据首次审稿中位约 492 天。两步走要预留时间，不要把 TAS 投稿时间压得太近。

## 4. Cover letter 要点（可直接改写）

> Dear Professor Dümbgen,
>
> We submit the enclosed manuscript, "Where do false signals die? A four-gate audit of null-distribution misspecification in high-dimensional screening," for consideration as a **Short Communication** in *Statistical Science*.
>
> The manuscript reports a controlled simulation study of a single question: when the null distribution is misspecified, at which screening gate does a false signal stop? In 300 independent runs, a planted misspecified signal passes BH-FDR correction, a split-half stability screen and a standardized effect-size threshold in all runs, and passes an independent-sample replication check in all 300 runs. Only an explicit check of the mechanism generating the null removes it. We also show that a widely used fixed effect-size cutoff of 0.03 changes from always rejecting to always accepting across designs solely as a function of $k$ and $n$, and give a standardized replacement calibrated over 16 designs.
>
> We consider this a Short Communication because it is a short simulation experiment that points out downsides of a widely used procedure that have hitherto gone unnoticed, within the scope of the new Short Communications platform. The manuscript is approximately 2,800 words with two tables and three figures, well within the 10-page bound.
>
> All simulations use a fixed seed and the code and data are available at https://github.com/pangkeng123/four-gate-audit. This is original work, not under consideration elsewhere.
>
> Sincerely,
> Ling Zhang
> 123533586@qq.com

## 5. 投稿前状态（已完成 / 待补）

**已完成**
- **数据与代码仓库**：`https://github.com/pangkeng123/four-gate-audit`（Public，30 文件），稿件末尾链接与 cover letter 均已替换。
- **参考文献核对**：12 条按 IMS 官方样例（`sts-sample.pdf` / `sts-sample.tex`）逐条重排：[11] 页码改为 222–226 并删去误混的栏目名；[3] 改为可查证的 2019 年 MetaScience / Replication Day 演讲；[12] 补出版地 Princeton, NJ；正文引用与文献列表一一对应。
- **Statement on AI use**：按 IMS 2026-11-08 生效的新政策，以独立专节置于参考文献紧前（见官方 `https://imstat.org/journals-and-publications/policy-on-use-of-ai/`）。逐项披露四类用途：Markdown→imsart LaTeX 转换与排版、实验/绘图脚本编写调试、书目信息与 IMS 格式核对、英文单句润色；并声明研究问题、四关框架、实验设计、数值结果均由作者在无 AI 参与下完成，AI 未撰写论文或整节，作者对全部内容负责。

**已完成**
- **作者与联系方式**：作者 Ling Zhang（张玲），邮箱 `123533586@qq.com` 已写入 LaTeX 主页脚与 PDF 首页（手机联系方式仅在本地记录，投稿时填 EJMS 系统，不写入公开仓库）。

**待补（需作者确认）**
1. **单位（Affiliation）✅ 已定**：Independent Scholar（独立学者），已写入 LaTeX 与 PDF。
2. **致谢 ✅ 已定**："The author thanks Liang Wenfeng."，置于 AI 声明之前（IMS 模板 acks 环境）。基金如有仍待补。
3. **EJMS 合规确认**：IMS 新政策要求"稿件声明 + EJMS 系统确认"双重披露，投稿时须在系统里确认本文符合 AI 政策；cover letter 首句写明投 Short Communications。
4. **AI 声明事实核对**：上述四类用途基于本次成稿实际过程，请作者确认与实际一致；如需写明具体工具名称/版本，或补充其他 AI 使用环节（如文献检索、翻译），告知后我同步修改正文与 EJMS 填法。
5. IMS 强烈建议投稿时同步公开预印本（如 arXiv），可选。

## 6. 第二步 TAS 预案（本稿被拒后）

- 若被拒但审稿意见认可实证：**扩回 25 页版**，恢复彩票审计、黎曼核查、四轮 PRNG 七组证据，投 TAS Statistical Practice 栏目（无版面费，强制代码复现条款对现有脚本有利）。
- 若被拒且意见认为"机制核对不算统计贡献"：走备选赛道 B，把主线改成元科学实证，投 Research Integrity and Peer Review 或 BMC Research Notes（Metascience）。
- 两版不同时投同一刊，避免一稿多投。

## 7. 新增两图的数据来源（可复现）

- **Figure 2**：`data/SC_figure2_points.py` 以固定种子 20261205 重放 E1 的随机流（场景顺序 S1→S2→S3→S4，与 `exp1_g2_vs_replication.py.main()` 完全一致），导出 300×4 个 $(r_{\text{split}}, r_{\text{rep}}, p_B)$ 点到 `SC_figure2_points.json`。重放后与 Table 2 四格逐项对账：S1 296/0/4/0、S2 2/183/1/114、S3 112/93/54/41、S4 300/0/0/0，完全一致。
- **Figure 3**：直接读取 `exp2_v_calibration_results.json` 的 `VN_curve`、`best_VN` 与 `fixed003_H0_pass_rate`，无重抽样、无手工取点。热图 4×4 百分比与 E2 原始结果一致（k=256 行全为 100%，k=9 行随 n 从 100% 降到 0%）。
- 两张图均由 `data/SC_build_figures.py` 生成，脚本与中间数据随仓库一起公开即可复现。

## 8. 边界声明

稿件 §6 的加密地址案例已注明"controlled experiments carry the argument"，避免 Statistical Science "不适合以案例研究为主的稿件"这一拒稿理由。正文未出现"replication"指代 G2，全部用 split-half stability / reliability screen；G3 的冗余性在 §2 主动声明。
