# linuxdo-welfare-filter

LINUX DO 福利羊毛 RSS 关键词过滤器：拉取福利羊毛分类 RSS，按关键词过滤，只输出没见过的新帖，自动去重。纯 Python 标准库，零依赖。

## 用法

```bash
# 默认关键词（免费 API、白嫖、兑换码、限免、额度、API、模型、Gemini、Claude、DeepSeek、GPT、token）
python3 linuxdo_welfare_filter.py

# 自定义关键词
python3 linuxdo_welfare_filter.py -k API 免费 兑换码

# 不过滤，输出全部新帖
python3 linuxdo_welfare_filter.py --all
```

首次运行会把当前 RSS 里的帖子全部记为已见（输出命中关键词的），之后每次只输出新增的。已见 ID 存在同目录 `seen.json`，原子写入。

配合 cron 每 2 小时跑一次，就是一个最简版的羊毛盯梢：

```cron
0 */2 * * * cd /path/to/linuxdo-welfare-filter && python3 linuxdo_welfare_filter.py >> watch.log 2>&1
```

## 说明

- 数据源：https://linux.do/c/welfare/36.rss（公开 RSS，无需登录）
- 若直连被 Cloudflare 拦截，可改走代理或稍后重试
- 要求 Python 3.9+

## License

MIT
