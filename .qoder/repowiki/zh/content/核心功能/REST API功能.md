# REST API功能

<cite>
**本文引用的文件**
- [app.py](file://app.py)
- [main.py](file://main.py)
- [pyproject.toml](file://pyproject.toml)
- [templates/index.html](file://templates/index.html)
- [templates/detail.html](file://templates/detail.html)
- [templates/new.html](file://templates/new.html)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本项目基于 FastAPI 构建，提供一个简单的博客系统，包含网页端与 REST API 两套入口。REST API 提供文章列表查询、文章创建与删除等能力，采用内存存储，适合学习与演示用途。本文档聚焦于 REST API 的接口规范、数据返回格式、响应状态码、JSON 序列化机制以及最佳实践与故障排查建议。

## 项目结构
- 应用入口与路由定义集中在应用模块中，包含页面路由与 REST API 路由。
- 模板目录用于渲染网页端展示，与 API 路由相互独立。
- 项目配置文件声明了运行时依赖与版本要求。

```mermaid
graph TB
A["应用模块<br/>app.py"] --> B["REST API 路由<br/>GET /api/posts<br/>POST /api/posts<br/>DELETE /api/posts/{post_id}"]
A --> C["页面路由<br/>GET /<br/>GET /new<br/>POST /new<br/>GET /post/{post_id}"]
D["模板目录<br/>templates/*"] --> C
E["项目配置<br/>pyproject.toml"] --> A
```

图表来源
- [app.py:1-71](file://app.py#L1-L71)
- [pyproject.toml:1-13](file://pyproject.toml#L1-L13)

章节来源
- [app.py:1-71](file://app.py#L1-L71)
- [pyproject.toml:1-13](file://pyproject.toml#L1-L13)

## 核心组件
- 应用实例：创建 FastAPI 实例，注册路由与模板。
- 数据存储：内存中的文章列表与自增 ID。
- Pydantic 模型：用于请求体校验与序列化。
- REST API 路由：
  - GET /api/posts：列出所有文章。
  - POST /api/posts：创建新文章。
  - DELETE /api/posts/{post_id}：按 ID 删除文章。

章节来源
- [app.py:6-11](file://app.py#L6-L11)
- [app.py:14-16](file://app.py#L14-L16)
- [app.py:49-70](file://app.py#L49-L70)

## 架构总览
REST API 通过 FastAPI 自动序列化返回值为 JSON；请求体通过 Pydantic 模型进行自动解析与校验；删除操作通过列表推导式过滤目标文章，未命中时返回“未找到”语义信息。

```mermaid
graph TB
Client["客户端"] --> API["FastAPI 应用<br/>app.py"]
API --> Model["Pydantic 模型<br/>PostCreate"]
API --> Store["内存存储<br/>posts 列表"]
API --> JSON["JSON 序列化<br/>自动处理"]
JSON --> Client
```

图表来源
- [app.py:14-16](file://app.py#L14-L16)
- [app.py:49-70](file://app.py#L49-L70)

## 详细组件分析

### 文章列表获取（GET /api/posts）
- 功能概述：返回当前内存中的全部文章。
- 请求方式：GET
- URL 模式：/api/posts
- 请求参数：无
- 响应格式：JSON 数组，元素为文章对象
- 响应状态码：200 OK
- 数据返回格式：
  - 字段：id、title、content
  - 类型：id 为整数，title/content 为字符串
- JSON 序列化机制：FastAPI 自动将 Python 列表与字典序列化为 JSON。
- 错误处理：无显式异常抛出，若内部状态异常，将沿用 FastAPI 默认行为。

```mermaid
sequenceDiagram
participant C as "客户端"
participant F as "FastAPI 应用"
participant S as "内存存储"
participant J as "JSON 序列化"
C->>F : "GET /api/posts"
F->>S : "读取 posts 列表"
S-->>F : "返回 posts"
F->>J : "序列化为 JSON"
J-->>C : "200 OK + JSON 数组"
```

图表来源
- [app.py:49-51](file://app.py#L49-L51)

章节来源
- [app.py:49-51](file://app.py#L49-L51)

### 文章创建（POST /api/posts）
- 功能概述：接收请求体，校验后创建新文章并返回新文章。
- 请求方式：POST
- URL 模式：/api/posts
- 请求参数：JSON 对象（application/json）
  - 字段：title、content（均为必填字符串）
- 响应格式：JSON 对象，包含新建文章字段
- 响应状态码：201 Created
- JSON 序列化机制：FastAPI 自动将 Python 字典序列化为 JSON。
- 处理流程：
  1) 使用 Pydantic 模型解析与校验请求体。
  2) 生成新 ID 并构造文章对象。
  3) 追加到内存列表。
  4) 返回新建文章对象。
- 错误处理：当请求体不符合模型定义时，FastAPI 将返回 422 Unprocessable Entity；成功时返回 201。

```mermaid
sequenceDiagram
participant C as "客户端"
participant F as "FastAPI 应用"
participant M as "Pydantic 模型"
participant S as "内存存储"
participant J as "JSON 序列化"
C->>F : "POST /api/posts {title, content}"
F->>M : "解析与校验请求体"
M-->>F : "校验通过"
F->>S : "追加新文章并分配 ID"
S-->>F : "更新后的 posts"
F->>J : "序列化为 JSON"
J-->>C : "201 Created + 新文章 JSON"
```

图表来源
- [app.py:54-60](file://app.py#L54-L60)
- [app.py:14-16](file://app.py#L14-L16)

章节来源
- [app.py:54-60](file://app.py#L54-L60)
- [app.py:14-16](file://app.py#L14-L16)

### 文章删除（DELETE /api/posts/{post_id}）
- 功能概述：根据文章 ID 删除对应文章，返回语义化的删除结果。
- 请求方式：DELETE
- URL 模式：/api/posts/{post_id}
- 路径参数：post_id（整数）
- 响应格式：JSON 对象
  - 字段：detail（字符串）
  - 取值："deleted" 或 "not found"
- 响应状态码：200 OK
- 处理逻辑：
  1) 从内存列表中移除匹配 ID 的文章。
  2) 若删除前后长度相同，表示未找到该 ID，返回 "not found"。
  3) 否则返回 "deleted"。
- 错误处理：未命中时返回 "not found"，不抛出异常；成功时返回 "deleted"。

```mermaid
flowchart TD
Start(["函数入口"]) --> ReadPosts["读取内存中的 posts"]
ReadPosts --> Filter["过滤掉指定 ID 的文章"]
Filter --> Compare{"删除前后长度是否相同？"}
Compare --> |是| NotFound["返回 {detail: not found}"]
Compare --> |否| Deleted["返回 {detail: deleted}"]
NotFound --> End(["函数退出"])
Deleted --> End
```

图表来源
- [app.py:63-70](file://app.py#L63-L70)

章节来源
- [app.py:63-70](file://app.py#L63-L70)

### API 接口规范汇总
- GET /api/posts
  - 方法：GET
  - 参数：无
  - 成功响应：200 OK，JSON 数组
  - 失败响应：无显式错误路径
- POST /api/posts
  - 方法：POST
  - Content-Type：application/json
  - 请求体字段：title（字符串）、content（字符串）
  - 成功响应：201 Created，JSON 对象
  - 失败响应：422 Unprocessable Entity（请求体不符合模型）
- DELETE /api/posts/{post_id}
  - 方法：DELETE
  - 路径参数：post_id（整数）
  - 成功响应：200 OK，JSON 对象
    - 未命中：{"detail": "not found"}
    - 已删除：{"detail": "deleted"}

章节来源
- [app.py:49-51](file://app.py#L49-L51)
- [app.py:54-60](file://app.py#L54-L60)
- [app.py:63-70](file://app.py#L63-L70)

## 依赖分析
- 运行时依赖：
  - fastapi：提供 Web 框架与路由、自动 OpenAPI 文档、JSON 序列化。
  - python-multipart：支持 multipart 表单解析（网页端表单使用）。
  - uvicorn：ASGI 服务器（可直接运行）。
  - jinja2：模板渲染（网页端使用）。
- 版本与兼容性：
  - Python >= 3.12
  - 项目版本 0.1.0，未声明明确 API 版本号。

```mermaid
graph TB
P["项目<br/>pyproject.toml"] --> FA["fastapi"]
P --> PM["python-multipart"]
P --> UV["uvicorn"]
P --> JJ["jinja2"]
FA --> Core["FastAPI 核心"]
PM --> Forms["表单解析"]
UV --> Server["ASGI 服务器"]
JJ --> Tpl["模板引擎"]
```

图表来源
- [pyproject.toml:7-12](file://pyproject.toml#L7-L12)

章节来源
- [pyproject.toml:1-13](file://pyproject.toml#L1-L13)

## 性能考虑
- 存储层为内存列表，适合小规模演示；在高并发或大数据量场景下，建议迁移到数据库与缓存层，并引入分页与索引优化。
- JSON 序列化由 FastAPI 自动完成，无需手动处理；但大量数据返回时需关注网络带宽与客户端渲染开销。
- 删除操作使用列表推导式，时间复杂度 O(n)，n 为文章总数；如需高频删除，建议引入更高效的数据结构或持久化索引。

## 故障排查指南
- 请求体格式错误（非 JSON 或字段缺失）：
  - 现象：返回 422 Unprocessable Entity
  - 处理：检查 Content-Type 与字段名/类型
- 删除未命中 ID：
  - 现象：返回 {"detail": "not found"}
  - 处理：确认 post_id 是否正确
- 服务启动问题：
  - 确认依赖安装与 Python 版本满足要求
  - 使用 ASGI 服务器运行应用（例如 uvicorn）

章节来源
- [app.py:54-60](file://app.py#L54-L60)
- [app.py:63-70](file://app.py#L63-L70)
- [pyproject.toml:6](file://pyproject.toml#L6)

## 结论
本项目以最小实现展示了 FastAPI 的核心能力：自动路由、请求体解析与校验、JSON 序列化与状态码控制。REST API 设计简洁，适合入门学习；生产环境建议补充数据库、鉴权、分页、限流与完善的错误处理机制。

## 附录

### curl 示例
- 获取文章列表
  - curl -X GET http://localhost:8000/api/posts
- 创建文章
  - curl -X POST http://localhost:8000/api/posts -H "Content-Type: application/json" -d '{"title":"示例标题","content":"示例内容"}'
- 删除文章
  - curl -X DELETE http://localhost:8000/api/posts/1

### Python requests 示例
- 获取文章列表
  - requests.get("http://localhost:8000/api/posts").json()
- 创建文章
  - requests.post("http://localhost:8000/api/posts", json={"title":"示例标题","content":"示例内容"}).json()
- 删除文章
  - requests.delete("http://localhost:8000/api/posts/1").json()

### Postman 测试截图
- 由于本仓库未包含截图，请在 Postman 中按以下步骤操作：
  - 新建请求，选择方法与 URL
  - 在 Body 选项卡选择 raw 并设置 Content-Type 为 application/json
  - 输入 JSON 请求体（如 title、content）
  - 点击 Send 查看响应状态码与响应体

### status_code 参数使用
- 在创建接口中，通过装饰器参数显式设置响应状态码为 201，使 API 行为与语义一致。
- 其他接口未显式设置状态码，默认遵循 FastAPI 的常规约定。

章节来源
- [app.py:54](file://app.py#L54)

### API 版本管理策略
- 当前项目未声明 API 版本号（如 v1），建议在 URL 中加入版本前缀（如 /api/v1/posts），以便未来演进与向后兼容。

章节来源
- [pyproject.toml:3](file://pyproject.toml#L3)