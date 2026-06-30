# AI Agent Platform — 运行指南

## 方式一：Docker 一键启动（推荐）

```bash
cd agent-platform
docker compose up -d
```

前端 http://localhost:3000 · 后端 http://localhost:8001 · API 文档 http://localhost:8001/docs

停止：`docker compose down`    重建：`docker compose up -d --build`

## 方式二：手动启动

### 环境要求

- Python 3.10+
- Node.js 18+
- DeepSeek API Key（或其他 OpenAI 兼容的 API Key）

## 第一步：配置 API Key

编辑 `backend\.env` 文件，填入你的 API Key：

```env
DEEPSEEK_API_KEY=sk-你的key
```

> 如果用 OpenAI，填 `OPENAI_API_KEY`；如果用 Claude，填 `ANTHROPIC_API_KEY`。

## 第二步：安装依赖

```bash
# 后端依赖（在项目根目录下执行）
cd agent-platform/backend
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

## 第三步：启动服务

需要开两个终端窗口。

**终端 1 — 启动后端：**

```bash
cd agent-platform/backend
python -m uvicorn app.main:app --port 8010
```

看到 `Uvicorn running on http://127.0.0.1:8010` 表示成功。如果端口被占用，换个端口号（如 8011），同时修改 `frontend\vite.config.ts` 里的 proxy target 为对应端口。

**终端 2 — 启动前端：**

```bash
cd agent-platform/frontend
npm run dev
```

看到 `Local: http://localhost:5173` 表示成功。如果端口被占用，Vite 会自动换一个端口，注意看终端输出的实际地址。

## 第四步：打开浏览器

访问前端地址（通常是 `http://localhost:5173`），进入 Agent 平台。

## 第五步：创建并使用 Agent

1. 点击 **New Agent** 按钮
2. 填写配置：
   - Name：任意名称，如"数据分析助手"
   - System Prompt：设定 Agent 的角色和行为
   - Tools：勾选需要的工具（如 `python_repl`、`web_search`）
   - LLM Provider：选择 `DeepSeek`
   - Model：填写 `deepseek-chat`
   - Max Iterations：建议 10-15
3. 点击 **OK** 保存
4. 在 Agent 列表中找到刚创建的 Agent，点击聊天气泡图标
5. 在输入框输入问题，按 Enter 发送
6. 右侧面板实时显示 Agent 的思考链路和工具调用过程

## 示例对话

```
用户: 用 Python 帮我计算 1234 × 5678，然后把结果乘以 2
```

Agent 会展示完整的 ReAct 循环：
1. 💭 思考 → 需要调用 Python 工具
2. 🔧 调用 `python_repl`，执行代码
3. 📋 获取结果
4. ✅ 输出最终答案

## 常见问题

**Q: 发送消息后一直转圈？**
- 检查 `.env` 里 API Key 是否正确填写
- 检查 Agent 创建时 LLM Provider 和 Model 是否填写正确
- 查看后端终端是否有报错

## 第六步：使用 RAG 知识库（可选）

### 上传文档

1. 在 Agent 列表中点击编辑图标（铅笔），打开编辑窗口
2. 在表单下方会看到 **Knowledge Base** 区域
3. 拖拽或点击上传 PDF、Word、TXT、Markdown 等文件
4. 上传后自动切片、向量化、存入 ChromaDB

### 在对话中使用

1. 编辑 Agent 时，在 Tools 中勾选 `knowledge_search`
2. System Prompt 中加入提示：
   ```
   如果用户的问题涉及已上传文档的内容，先调用 knowledge_search 检索知识库。
   ```
3. 进入对话，Agent 会先检索本地文档再回答，并标注引用来源

### 首次使用注意

- 首次使用会下载 ONNX 嵌入模型（~79MB），请等待下载完成
- 模型下载后缓存在本地，后续使用无需再次下载

---

**Q: 前端页面空白？**
- 确认后端已启动且前端代理端口一致
- 前端终端是否有编译错误

**Q: 端口被占用？**
- 后端换端口：`--port 8011`，同步改 `vite.config.ts` 的 proxy target
- 前端换端口：`npm run dev -- --port 5174`
