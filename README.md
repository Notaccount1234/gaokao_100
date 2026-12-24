# 高考作文生成系统

> 基于 **FastAPI + OpenAI SDK + Vue 3** 的全栈 Web 应用，运用提示工程策略控制大语言模型输出高考满分级别作文。

## 项目结构

```
1-fast-api-web-openai-sdk/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── main.py             # 应用入口，路由注册
│   │   ├── schemas.py          # Pydantic 请求/响应模型
│   │   ├── core/
│   │   │   ├── config.py       # 环境变量配置
│   │   │   ├── security.py     # JWT + 密码哈希
│   │   │   └── deps.py         # 依赖注入（DB、当前用户）
│   │   ├── models/
│   │   │   └── database.py     # SQLAlchemy 异步模型 + 建表
│   │   ├── prompts/
│   │   │   └── system_prompt.py# ★ 提示工程核心：系统提示词
│   │   ├── services/
│   │   │   └── openai_service.py # OpenAI SDK 调用 + 流式输出
│   │   └── routers/
│   │       ├── auth.py         # 注册/登录
│   │       ├── essays.py       # 作文生成/列表/详情/删除/评分
│   │       ├── _stream.py      # SSE 流式生成器
│   │       └── admin.py        # 管理员用户管理
│   ├── requirements.txt
│   ├── .env.example
│   └── data/                   # SQLite 数据库
├── frontend/                   # Vue 3 + Vite 前端
│   ├── src/
│   │   ├── views/              # 5 个页面组件
│   │   ├── stores/auth.js      # Pinia 状态管理
│   │   ├── api/index.js        # API 封装 + SSE 处理
│   │   └── assets/main.css     # 水墨书法风格主题
│   └── vite.config.js          # /api 代理到后端
├── docs/                       # 提示工程文档
│   ├── gaokao_essay_examples.md        # 满分作文示例 + 分析
│   └── prompt_engineering_analysis.md  # 提示工程策略详解
└── outputs/
    └── prompt_engineering_analysis.md  # 输出文档副本
```

## 功能特性

### 后端
- **用户系统**：JWT 认证、多用户支持、管理员角色
- **作文生成**：SSE 流式输出，实时展示思维链 + 正文
- **作文管理**：历史记录、详情查看、删除
- **智能评分**：五维度评分（立意/结构/语言/思想/创新），各 20 分
- **管理后台**：用户列表、作文统计、用户删除

### 提示工程策略（核心）
系统提示词 (`backend/app/prompts/system_prompt.py`) 综合运用七种策略：

| 策略 | 实现方式 |
|------|----------|
| 角色提示 | 设定为"高考语文阅卷组组长" |
| 少样本引导 | 嵌入满分作文规律分析 |
| 思维链 (CoT) | 强制先输出[思考过程]再输出[正文] |
| 结构化输出 | 引论→本论3段→结论 |
| 负向提示 | 明确禁止陈词滥调 |
| 温度控制 | creativity_level 0-1 映射到 temperature 0.3-0.9 |
| 约束规格 | 字数/文体/论据数量量化约束 |

### 前端
- Vue 3 Composition API + Vite + Pinia + Vue Router
- 水墨书法风格 UI（暖米色底、墨黑文字、印章红点缀）
- 实时思维链面板 + 流式作文输出
- 作文历史管理 + 五维度评分展示

## 快速开始

### 1. 后端

```bash
cd backend

# 创建虚拟环境（可选）
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
copy .env.example .env
# 编辑 .env，填入你的 OpenAI API Key

# 启动服务
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端启动后自动创建 SQLite 数据库并生成管理员账户：
- 用户名：`admin`
- 密码：`admin123`

API 文档：http://127.0.0.1:8000/docs

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

前端启动后访问：http://localhost:5173

## API 接口

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | `/api/auth/register` | 否 | 注册用户 |
| POST | `/api/auth/login` | 否 | 登录获取 JWT |
| POST | `/api/essays/generate` | 是 | 流式生成作文 (SSE) |
| GET | `/api/essays` | 是 | 获取我的作文列表 |
| GET | `/api/essays/{id}` | 是 | 获取作文详情 |
| DELETE | `/api/essays/{id}` | 是 | 删除作文 |
| POST | `/api/essays/{id}/score` | 是 | 对已保存作文评分 |
| POST | `/api/essays/score` | 是 | 对任意文本评分 |
| GET | `/api/admin/users` | 管理员 | 用户列表 |
| DELETE | `/api/admin/users/{id}` | 管理员 | 删除用户 |

## 技术栈

- **后端**：FastAPI, SQLAlchemy (async), SQLite, python-jose (JWT), passlib (bcrypt), OpenAI SDK
- **前端**：Vue 3, Vite, Pinia, Vue Router
- **大模型**：OpenAI API (默认 gpt-4o，可在 .env 中配置)