# 央行金融统计与社融报告

这是一款用于查询中国人民银行公开统计数据的 DeepFin 客户端 Skill。支持按年份和关键词查找央行原表、按时间区间查询社融明细，以及生成社融月报和周报。项目与中国人民银行无隶属关系。

> **服务状态（2026 年 12 月 13 日）**  
> v1.0.0 客户端已发布，默认连接 https://deepfin.vip 。发布前检查时，生产站点的统计目录返回 HTTP 404，社融查询返回 HTTP 405。生产接口启用前，默认连接无法完成这两类查询。已有兼容 DeepFin 服务的用户可通过 `DEEPFIN_BASE_URL` 指定服务地址。

## 安装

前往 [v1.0.0 发布页](https://github.com/wangcaiandcat-netizen/pbc-social-financing/releases/tag/v1.0.0) 下载对应 ZIP，使用同页的 `SHA256SUMS.txt` 核对文件。

- WorkBuddy 可导入 `pbc-social-financing-workbuddy-v1.0.0.zip`。
- SkillHub 发布包为 `pbc-social-financing-skillhub-v1.0.0.zip`。也可在支持从 GitHub 导入的工具中选择本仓库根目录。

两个 ZIP 内容相同，根目录为 `SKILL.md` 和 `scripts/query.py`，仅依赖 Python 3.10+ 标准库。GitHub 自动生成的源码归档包含外层目录。安装包没有内置数据库、爬虫、凭据或后台服务。

## 使用

可以询问“列出今年四家大型银行的票据融资余额和各项贷款占比”或“生成指定月份的全国社融月报”。在本目录下也可直接运行以下命令。

```bash
python3 scripts/query.py
python3 scripts/query.py --mode weekly --to 2026-11-15
python3 scripts/query.py --mode history --from 2025-01 --to 2026-10 --json
python3 scripts/query.py --catalog --year-from 2025 --year-to 2026 --keyword 票据融资 --brief
```

查询接口使用 HTTPS。自建服务也支持本机环回 HTTP。若服务要求鉴权，请在宿主中设置具备 `market:read` 权限的 `DEEPFIN_MARKET_API_KEY`，只向可信实例发送凭据。请求仅传输查询参数和可选的鉴权信息。

## 数据口径

数据来源为[中国人民银行调查统计司](https://www.pbc.gov.cn/diaochatongjisi/116219/116319/index.html)，可用期间由所连服务的入库情况决定。周报采用截止日及以前的最近统计期，不能据此推定当天的发布状态。金额、百分比和百分点应分开使用。混合单位表须按行列核对，单位不明时保留原值并注明不确定性。
