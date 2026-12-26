# G4 External Calibration — Quote & Scope Confirmation / 外部 G4 标定报价与范围确认单模板

> Fill in `[ ]` fields before sending. Keep account details and private profiles out of the public repository.
> 发送前替换 `[ ]` 占位符；收款账户信息与私有 profile 不要写进公开仓库。
> Reference / 依据：`docs/G4_CALIBRATION_SERVICE.md`、`docs/G4_CHECKLIST.md`

---

## ENGLISH

### Quote header

| Field | Entry |
|---|---|
| Quote No. | `[G4-YYYYMMDD-01]` |
| Date / Valid until | `[YYYY-MM-DD]` / `[YYYY-MM-DD, 14 days]` |
| Prepared for | `[Client / institution, contact]` |
| Prepared by | `pangkeng123` — `four-gate-audit` |
| Engagement tier | `[L1 / L2 / L3]` |

### 1. Scope

| Item | Entry |
|---|---|
| Dataset & domain | `[e.g. 256-bit key material / medical instrument counts / experimental batches]` |
| Assumed null `q` | `[specify q, e.g. uniform 1/k, or observed baseline]` |
| Binning scheme | `[k bins, resolution, why these bins]` |
| Mechanism evidence available (M1) | `[source code / disclosure / physical process / instrument spec / none yet]` |
| Independent controls available (M3) | `[negative control source, or "to be designed in L2"]` |
| Deliverables | `[L1: M1–M4 private profile + 1 annotated diagnostic run + short written justification]` / `[L2: q_M derivation + direction check vs Delta(q_M,q) + negative-control design + binning adaptation + minimal breaking test vectors + private profile + auditable run]` / `[L3: multi-batch V_diag tracking + versioned G4 records + drift alerts + manual-threshold change log]` |
| Turnaround | `[L1: 2–3 business days / L2: 3–5 business days / L3: rolling, quarterly commitment]` |
| Revisions | 1 revision round included |

### 2. Fee

List prices are in **USD**, fixed scope, fixed fee, **not hourly**. For clients settling in mainland China, the CNY equivalent is calculated at the spot rate on the invoice date.

| Tier | Fee | Billing terms |
|---|---|---|
| **L1 — Calibration review** | **US$450** / dataset | Invoiced on delivery (no deposit) |
| **L2 — Full external calibration** | **from US$2,500** / engagement | 50% deposit, 50% on delivery |
| **L3 — Ongoing monitoring** | **US$600–1,000 / month** | Monthly in advance, quarterly commitment |

Add-ons (agreed in writing before work starts):

- Rush delivery **+30%**: compressed turnaround or weekend work.
- Additional dataset or additional mechanism hypothesis: **US$200–300** each.
- L2 final fixed fee is confirmed after the scoping note, based on binning adaptation and control design.

**Selected engagement fee:** `[US$ ______ ]` · **Deposit:** `[US$ ______ ]` · **Balance:** `[US$ ______ ]`

### 3. Payment

Payment rails are agreed per engagement; no account details are published in the repository.

- **USD settlement:** international bank transfer / wire to an overseas USD account, or a mutually agreed USD rail (e.g. PayPal or Payoneer). Preferred rail and invoicing details are exchanged privately after scope is confirmed.
- **CNY settlement:** Alipay, WeChat Pay, or domestic bank transfer at the spot rate on the invoice date.
- **GitHub Sponsors is not a payment channel for this service.** GitHub is used for scoping and issues only.
- **Chosen rail:** `[ ______ ]` · **Invoice to:** `[ ______ ]`

### 4. Integrity terms

- The public CLI, analytic formula, and published paper numbers stay free and independently reproducible. No paid tier changes the formula or hides a switch that would make a public result look different.
- **The fee is independent of the outcome.** G4 is a falsification gate, not a certificate of truth; no tier guarantees a passing verdict.
- **No M1 → no claim; no M3 → no specificity.** If mechanism facts or independent controls are unavailable, the engagement stops at a warning rather than producing a finding, and is billed per the agreed scope.
- Manual threshold adjustments are always echoed as `manual_knobs`; private profiles are kept client-side and never shipped with the package.
- Client data, private profiles, and the M1–M4 record are treated as confidential and are not committed to any public repository.

### 5. Acceptance & confirmation

**Acceptance:** deliverables listed in §1 are delivered within the agreed turnaround, with the reproducible command line and either the completed M1–M4 record or an explicit stop condition.

| Client confirmation | Provider confirmation |
|---|---|
| Name / signature: `[ ______ ]` | `pangkeng123` |
| Date: `[ ______ ]` | Date: `[ ______ ]` |

### 6. Ready-to-send scoping note (copy/paste)

> I would like to quote an external G4 calibration engagement.
> Dataset / domain: `[...]`. Assumed null `q` and binning: `[...]`.
> Independent mechanism evidence currently available (M1): `[...]`.
> Independent controls (M3): `[...]`. Preferred tier: `[L1 / L2 / L3]`; desired turnaround: `[...]`.
> Please confirm the fixed scope, fee, and payment rail before invoicing.

---

## 中文

### 报价抬头

| 项目 | 内容 |
|---|---|
| 报价编号 | `[G4-YYYYMMDD-01]` |
| 日期 / 有效期 | `[YYYY-MM-DD]` / `[YYYY-MM-DD，14 天]` |
| 报价对象 | `[客户 / 机构，联系人]` |
| 报价方 | `pangkeng123` — `four-gate-audit` |
| 服务档位 | `[L1 / L2 / L3]` |

### 1. 服务范围

| 项目 | 内容 |
|---|---|
| 数据集与领域 | `[例：256 位密钥材料 / 医疗仪器计数 / 实验批次]` |
| 假设零分布 `q` | `[写明 q，如均匀 1/k 或观测基线]` |
| 分箱方案 | `[k 个箱、分辨率、分箱依据]` |
| 已有机制证据（M1） | `[源代码 / 公开披露 / 物理过程 / 仪器规格 / 暂无]` |
| 独立对照（M3） | `[阴性对照来源，或"由 L2 设计"]` |
| 交付物 | `[L1：单数据集 M1–M4 私有 profile + 1 次带注释的诊断运行 + 一页书面依据]` / `[L2：q_M 推导与 Δ(q_M,q) 方向核对 + 阴性对照设计与标定 + 分箱适配 + 最小破坏性测试向量 + 私有 profile + 可复现结果]` / `[L3：多批次 V_diag 跟踪 + 版本化 G4 记录 + 漂移告警 + 手工阈值变更日志]` |
| 周期 | `[L1：2–3 工作日 / L2：3–5 工作日 / L3：滚动，季度起签]` |
| 修订 | 含 1 次修订 |

### 2. 费用

标价单位为**美元**，固定范围、固定费用，**不按小时计费**。国内客户按开票日汇率折合人民币结算。

| 档位 | 费用 | 收款条件 |
|---|---|---|
| **L1 — 校准复核** | **US$450** / 数据集 | 交付后开票，无预付 |
| **L2 — 完整外部标定** | **from US$2,500** / 项目 | 50% 预付 + 50% 交付 |
| **L3 — 持续监测** | **US$600–1,000 / 月** | 按月预付，季度起签 |

加项（开工前书面确认）：

- 加急交付 **+30%**：压缩周期或周末作业。
- 增加一个数据集或一套机制假设：**US$200–300** / 项。
- L2 的最终固定价在收到范围说明后，依分箱适配与对照设计复杂度确认。

**本次选定档位费用：** `[US$ ______ ]` · **预付：** `[US$ ______ ]` · **尾款：** `[US$ ______ ]`

### 3. 付款方式

付款通道逐单商量，账户细节不公开在仓库中。

- **美元结算：** 国际银行电汇至境外美元账户，或双方商定的其他美元通道（如 PayPal / Payoneer）；确认范围后私下交换收款方式与开票信息。
- **人民币结算：** 支付宝、微信或境内银行转账，按开票日汇率折算。
- **GitHub Sponsors 不作为本服务收款渠道**，GitHub 仅用于沟通范围与开 Issue。
- **选定通道：** `[ ______ ]` · **开票抬头：** `[ ______ ]`

### 4. 诚信条款

- 公开 CLI、解析公式与论文数值永久免费、可独立复现；任何付费档位都不改公式、不藏开关、不让公开结果失真。
- **费用与结论无关。** G4 是证伪门，不是真理证书；任何档位都不保证通过。
- **无 M1 则不作主张；无 M3 则无特异性。** 若机制事实或独立对照不可得，服务止于告警而非给出发现，按已约定范围计费。
- 手工阈值调整一律在 `manual_knobs` 中回显留痕；私有 profile 留在客户侧，不随包分发。
- 客户数据、私有 profile 与 M1–M4 记录按保密处理，不提交到任何公开仓库。

### 5. 验收与确认

**验收标准：** 第 1 节所列交付物在约定周期内交付，附可复现命令行，以及完整的 M1–M4 记录或明确的终止条件说明。

| 客户确认 | 报价方确认 |
|---|---|
| 姓名 / 签字：`[ ______ ]` | `pangkeng123` |
| 日期：`[ ______ ]` | 日期：`[ ______ ]` |

### 6. 可直接发出的范围说明（复制即用）

> 我想咨询一次外部 G4 标定服务。数据集 / 领域：`[...]`；假设零分布 `q` 与分箱：`[...]`；
> 目前已有的独立机制证据（M1）：`[...]`；独立对照（M3）：`[...]`；
> 意向档位：`[L1 / L2 / L3]`；期望周期：`[...]`。
> 请在开票前确认固定范围、费用与付款通道。
