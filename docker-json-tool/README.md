# LunaTV JSON 工具（飞牛 Docker）

提供 Web 页面：Base58 → JSON、两份 JSON 合并、数组去重、结构校验和 JSON 下载。

## 飞牛部署

1. 上传/克隆本目录到飞牛 NAS。
2. 在 Docker 项目中选择本目录的 `docker-compose.yml`，构建并启动。
3. 浏览器访问 `http://飞牛NAS地址:8080`。

或在目录中运行：

```bash
docker compose up -d --build
```

## 功能

- Base58 转 JSON，支持 UTF-8 JSON 与 BOM。
- 支持 HTTP/HTTPS 配置源地址读取。
- 两份 JSON 递归合并；数组自动去重。
- LunaTV sites 按 key/api/name 等字段识别重复。
- 校验 JSON、sites 类型、站点 name/api，并报告冲突。
- 可复制结果或下载 JSON。

合并时第一份源优先，重复项保留第一份；第二份的新项追加。字段冲突保留源 1 并显示路径。

## 安全

建议仅在可信局域网访问，不要直接暴露公网。远程 URL 由 NAS 发起请求，请仅输入可信地址。
