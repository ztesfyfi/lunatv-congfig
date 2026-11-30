# LunaTV JSON 工具（飞牛 NAS Docker）

LunaTV JSON 在线处理工具，提供 Base58 转 JSON、JSON 合并去重、格式校验与结果下载。

## 飞牛 NAS 图形界面部署（无需 SSH 命令）

本目录的 Compose 已配置为直接从 GitHub 拉取项目源码构建，部署时不需要在 NAS 上执行 `git clone`、`curl` 或 `docker compose build` 命令。

1. 在飞牛 Docker 应用中进入 **项目 / Compose 项目**，选择新建项目。
2. 将本目录的 `compose.yaml` 内容粘贴到 Compose 配置编辑器；也可使用 `docker-compose.yml`。
3. 项目名称可填写 `lunatv-json-tool`，保存并点击部署/启动。
4. 部署完成后浏览器访问：`http://飞牛NAS的IP:8080`。

Compose 会自动从 GitHub 获取 `main` 分支的 `docker-json-tool` 目录并构建镜像。更新仓库代码后，在飞牛项目管理界面执行重新构建/重新部署即可获取新版。

### 修改访问端口

默认使用 NAS 的 `8080` 端口。如端口冲突，在 Compose 项目环境变量中设置：

- `LUNATV_JSON_TOOL_PORT=8088`

之后访问 `http://飞牛NAS的IP:8088`。容器内部端口固定为 8080。

## 功能

- Base58 转 JSON，支持 UTF-8 JSON 与 BOM。
- 从 HTTP/HTTPS 地址读取配置源。
- 两份 JSON 递归合并，数组自动去重。
- LunaTV sites 按 key/api/name 等字段识别重复。
- 校验 JSON、sites 类型、站点 name/api，并报告字段冲突。
- 复制结果或下载 JSON 文件。

合并规则：第一份源优先；第二份的新数组项目追加；字段冲突保留第一份并显示冲突路径。

## 健康检查

容器提供 `/health`，正常返回：

```json
{"status":"ok"}
```

## 安全提示

建议仅在可信局域网访问，不要直接暴露公网。远程 URL 由 NAS 发起请求，请只输入可信地址。
