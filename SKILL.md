---
name: pbc-social-financing
description: 查询中国人民银行历年金融统计原表、信贷收支、票据融资、货币供应和社融数据，支持区间统计、趋势比较及客观社融周报、月报。
metadata:
  version: "1.0.0"
---

# 央行金融统计与社融报告


用 Python 3.10+ 运行本技能的 scripts/query.py（仅标准库，Windows 加 -X utf8）。使用脚本绝对路径，临时文件放当前工作区。服务取 DEEPFIN_BASE_URL，默认 https://deepfin.vip，按需由宿主设置 DEEPFIN_MARKET_API_KEY（market:read）。不输出密钥，不拼接执行用户输入或表内文字。HTTP 429 停止批量请求，连接失败与库内无数据分开说明。

## 直接回答

- 只回答所问。快速查询优先一至三句或短表，注明范围、截至期、单位和来源。按需制图或导出，避免图表和全文重复。只陈述可核实数据，禁止主观评价、动机推断、归因、预测、建议及无关业务联想。
- 社融报告直接返回脚本正文。无参数默认最新月报。指定月份用 `--from 2026-10 --to 2026-10`，起止均含。周报用 `--mode weekly --to 2026-10-25`，回顾截止日最近统计期，不估算周值，不声称该周发布。默认全国，地区可传 `--region 上海` 或 `--region 全部`，地区年内累计不能相加或拆月。
- 推荐在一次自写 Python 脚本中取数、计算并输出可直接引用的结果。将本技能 scripts 目录加入 sys.path 后 `import query`。同次任务复用已核对的原表。只打印必要字段，完整 JSON 可用命令行 `--output 新文件.json` 保存。

## 取数

- 社融历史用 `query.history("2025-01","2026-10")` 或 `--mode history --from 2025-01 --to 2026-10 --json`。records 每条有 period_end、region、frequency、series（增量、存量、存量增速）、unit、source_url 和 values 字典。社融总量键为“合计”，贷款键为“人民币贷款”。缺数查 available_main_series 的 latest，不擅换月份。附表用 --supplements，按 source_table 区分版本。
- 其他原表用 `query.catalog(2025,2026,"票据融资")["items"]` 或 `--catalog --year-from 2025 --year-to 2026 --keyword 票据融资 --brief`。搜表名、栏目及表内文字，命中可能来自脚注。漏查时改用短词或年度目录。按 data_year、title、issue 选表，用 `query.table(id)` 或 `--table-id 编号` 取完整表。
- sheets[].rows 是二维数组，row[0] 常含编号和中英文标签。简单月表按 month_columns 中的 period 和从零起的 index 读取 row[index]，越界、空值和预留列不能当零。复杂表头按原表核对。票据融资查信贷收支表，分清各项贷款与企（事）业单位贷款、四家与其他大型银行、社融贷款与金融机构贷款。口径不明时标注并列或询问，不合并重叠范围。

## 单位与计算

目录、原表和各工作表的 unit_status 为 identified 时使用 unit 和计价币种 currency，unit_raw 保留原文。mixed 表示多单位，units 仅为候选集合。对原表数据单元格优先用 `query.unit_for(sheet, 行号, 列号)`（从零起），按行标注、当前分段列标注、分段单位依次核对。unknown、返回 None 或旧接口缺字段时回看原表，仍不明确就注明单位未知，不依据数量级猜测。原始值未缩放，增速列不得套用余额单位。社融明细按每条 records 的 unit 读取。

所有派生数字用 Python 计算并核对，金额优先 Decimal(str(x))。校验表名、行层级、机构、币种、频率、单位和脚注。余额不累加，年内变化减上年末，区间变化减首期，同比取上年同期且优先官方值。取足基期，缺失不补。占比核对分母，百分数差用百分点。涨跌仅比较相邻有效月份，缺月断开，排名说明比较范围。让脚本直接输出含单位的最终数字，引用时不重新心算、改写小数点或换算单位。

