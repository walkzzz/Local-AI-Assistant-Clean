# Local AI Assistant 使用示例

## 🚀 快速开始

### 1. 启动项目
```bash
# 确保环境已初始化
python scripts/init_project.py

# 启动 AI 助手
python main.py
```

### 2. 基础功能演示

## 📅 时间查询功能

```text
用户输入：现在几点？
AI回答：当前时间是 2025年09月25日 14:30:15

用户输入：今天几号
AI回答：今天是2025年09月25日，星期三
```

## 📚 RAG 文档检索功能

```text
用户输入：产品手册的核心参数
AI回答：根据文档检索结果，该产品的核心参数包括：
- 处理器：Intel i7-12700K
- 内存：32GB DDR4
- 存储：1TB NVMe SSD
- 显卡：NVIDIA RTX 4070...

用户输入：如何安装这个软件？
AI回答：基于技术文档，安装步骤如下：
1. 下载安装包...
2. 运行安装程序...
```

## ✍️ MCP 智能文本生成

### 通用文本生成
```text
用户输入：MCP生成200字人工智能发展短文
AI回答：人工智能作为21世纪最具变革性的技术之一，正在深刻改变着我们的生活方式和工作模式。从机器学习到深度学习，从自然语言处理到计算机视觉，AI技术不断突破边界...（约200字）

用户输入：MCP写文案：智能家居产品营销文案，突出便利性
AI回答：🏠 智慧生活，一触即达！我们的智能家居系统让您的家变成贴心管家。语音控制灯光、温度，手机远程监控安全，AI学习您的生活习惯...
```

### 文本摘要
```text
用户输入：MCP摘要：今日科技新闻：OpenAI发布GPT-5模型，性能提升显著。苹果推出新款Vision Pro，增强现实体验升级。特斯拉自动驾驶技术获得重大突破，安全性大幅提升。
AI回答：📰 今日科技要闻摘要：
• OpenAI发布GPT-5，性能大幅提升
• 苹果Vision Pro新品发布，AR体验升级  
• 特斯拉自动驾驶安全性重大突破
```

## 🌍 MCP 多语言翻译

### 中英互译
```text
用户输入：MCP翻译为英文：今天天气很好，适合出游
AI回答：The weather is very nice today, perfect for an outing.

用户输入：翻译成中文：Hello World, this is a beautiful day!
AI回答：你好世界，这是美好的一天！

用户输入：MCP中英文：人工智能正在改变世界
AI回答：Artificial intelligence is changing the world.
```

### 多语言支持
```text
用户输入：MCP翻译：将"感谢您的帮助"翻译成日语
AI回答：ご協力ありがとうございます。

用户输入：翻译成韩语：我很高兴认识你
AI回答：당신을 만나서 매우 기쁩니다.
```

## 🎨 MCP 智能图像生成

### 基础图像生成
```text
用户输入：MCP画图：一只戴围巾的柯基在雪地奔跑，风格卡通
AI回答：🎨 正在生成图像...
[图像生成中，使用豆包模型]
- 尺寸：1024x1024 (正方形)
- 风格：卡通风格
- 提示词：柯基犬、围巾、雪地、奔跑
✅ 图像生成完成！

用户输入：豆包生图：星空下的露营帐篷，风景摄影风格
AI回答：🖼️ 图像生成参数：
- 模型：doubao-seed-1.6
- 尺寸：1280x720 (横向风景)
- 风格：风景摄影
✅ 已生成星空露营场景图片！
```

### 高级参数控制
```text
用户输入：MCP图片：科幻城市夜景，赛博朋克风格，竖向构图
AI回答：🚀 科幻图像生成中...
- 尺寸：720x1280 (竖向)
- 风格：赛博朋克
- 质量：高精度渲染
✅ 未来城市夜景图片生成完成！
```

## 💻 MCP 智能代码生成

### Python 开发
```text
用户输入：MCP写代码：Python读取Excel文件并输出前10行
AI回答：```python
import pandas as pd

def read_excel_first_10_rows(file_path):
    """读取Excel文件的前10行"""
    try:
        # 读取Excel文件
        df = pd.read_excel(file_path)
        
        # 输出前10行
        print("Excel文件前10行数据：")
        print(df.head(10))
        
        return df.head(10)
    except Exception as e:
        print(f"读取文件时出错：{e}")
        return None

# 使用示例
file_path = "data.xlsx"
result = read_excel_first_10_rows(file_path)
```
✅ 代码已在E2B沙箱中验证通过！

用户输入：MCP代码：FastAPI创建简单的用户管理API
AI回答：```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="用户管理API")

# 数据模型
class User(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int] = None

# 模拟数据库
users_db = []

@app.get("/users", response_model=List[User])
async def get_users():
    """获取所有用户"""
    return users_db

@app.post("/users", response_model=User)
async def create_user(user: User):
    """创建新用户"""
    users_db.append(user)
    return user

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    """根据ID获取用户"""
    for user in users_db:
        if user.id == user_id:
            return user
    raise HTTPException(status_code=404, detail="用户不存在")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```
✅ API代码生成完成，可直接运行！
```

### JavaScript 开发
```text
用户输入：MCP写代码：Node.js Express服务器，包含用户注册和登录
AI回答：```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');

const app = express();
app.use(express.json());

// 模拟用户数据库
const users = [];
const JWT_SECRET = 'your-secret-key';

// 用户注册
app.post('/register', async (req, res) => {
    try {
        const { username, password, email } = req.body;
        
        // 检查用户是否已存在
        const existingUser = users.find(u => u.username === username);
        if (existingUser) {
            return res.status(400).json({ error: '用户名已存在' });
        }
        
        // 密码加密
        const hashedPassword = await bcrypt.hash(password, 10);
        
        // 创建新用户
        const newUser = {
            id: users.length + 1,
            username,
            email,
            password: hashedPassword
        };
        
        users.push(newUser);
        
        res.status(201).json({ 
            message: '注册成功', 
            userId: newUser.id 
        });
    } catch (error) {
        res.status(500).json({ error: '服务器错误' });
    }
});

// 用户登录
app.post('/login', async (req, res) => {
    try {
        const { username, password } = req.body;
        
        // 查找用户
        const user = users.find(u => u.username === username);
        if (!user) {
            return res.status(401).json({ error: '用户名或密码错误' });
        }
        
        // 验证密码
        const validPassword = await bcrypt.compare(password, user.password);
        if (!validPassword) {
            return res.status(401).json({ error: '用户名或密码错误' });
        }
        
        // 生成JWT token
        const token = jwt.sign(
            { userId: user.id, username: user.username },
            JWT_SECRET,
            { expiresIn: '24h' }
        );
        
        res.json({ 
            message: '登录成功', 
            token,
            user: { id: user.id, username: user.username, email: user.email }
        });
    } catch (error) {
        res.status(500).json({ error: '服务器错误' });
    }
});

// 启动服务器
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`服务器运行在端口 ${PORT}`);
});
```
✅ Express服务器代码生成完成！
```

### Unreal Engine 蓝图/C++
```text
用户输入：MCP写代码：Unreal Engine角色移动控制蓝图
AI回答：🎮 Unreal Engine 角色移动系统：

**蓝图逻辑：**
```cpp
// C++ 角色移动组件
UCLASS()
class GAMEPROJECT_API APlayerCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    APlayerCharacter();

protected:
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

    // 移动函数
    void MoveForward(float Value);
    void MoveRight(float Value);
    void StartJump();
    void StopJump();

private:
    // 移动参数
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Movement", meta = (AllowPrivateAccess = "true"))
    float MovementSpeed = 600.0f;
    
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Movement", meta = (AllowPrivateAccess = "true"))  
    float JumpHeight = 600.0f;
};

// 实现文件
void APlayerCharacter::MoveForward(float Value)
{
    if (Controller && Value != 0.0f)
    {
        const FRotator YawRotation(0, Controller->GetControlRotation().Yaw, 0);
        const FVector Direction = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X);
        AddMovementInput(Direction, Value);
    }
}

void APlayerCharacter::MoveRight(float Value)
{
    if (Controller && Value != 0.0f)
    {
        const FRotator YawRotation(0, Controller->GetControlRotation().Yaw, 0);
        const FVector Direction = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y);
        AddMovementInput(Direction, Value);
    }
}
```

**蓝图节点配置：**
- Input Action: MoveForward → Bind to W/S keys
- Input Action: MoveRight → Bind to A/D keys  
- Input Action: Jump → Bind to Spacebar
✅ Unreal角色移动系统生成完成！
```

## 🎵 MCP 智能语音合成

### 中文语音合成
```text
用户输入：MCP合成语音：欢迎使用AI助手，音色沉稳男声
AI回答：🎵 语音合成中...
- 文本：欢迎使用AI助手
- 音色：zh-CN-YunxiNeural (沉稳男声)
- 语速：标准 (+0%)
- 音调：标准 (+0Hz)
- 格式：MP3
✅ 语音文件生成完成！已保存到本地。

用户输入：MCP语音：今天天气真不错，适合出去走走，用温柔女声
AI回答：🎶 正在合成语音...
- 音色：zh-CN-XiaoxiaoNeural (温柔女声-小小)
- 参数：语速+0%，音调+0Hz，音量+0%
✅ 语音合成完成！
```

### 多语言语音合成
```text
用户输入：MCP合成语音：Hello, welcome to our AI assistant，英文女声
AI回答：🎤 英文语音合成中...
- 文本：Hello, welcome to our AI assistant
- 音色：en-US-JennyNeural (Jenny女声)
- 语言：英语(美国)
✅ 英文语音生成完成！

用户输入：MCP语音：こんにちは、AI アシスタントです，日语男声
AI回答：🗾 日语语音合成...
- 音色：ja-JP-KeitaNeural (Keita男声)
- 语言：日语
✅ 日语语音文件已生成！
```

## 🔧 高级功能示例

### 组合功能使用
```text
用户输入：先翻译这段话为英文，然后生成语音：人工智能正在改变我们的世界
AI回答：
🌍 第一步 - 翻译：
英文翻译：Artificial intelligence is changing our world.

🎵 第二步 - 语音合成：
- 文本：Artificial intelligence is changing our world
- 音色：en-US-AriaNeural (Aria女声)
✅ 翻译和语音合成都已完成！

用户输入：根据"智能家居控制系统"这个主题，先生成一份技术文档摘要，然后画一张系统架构图
AI回答：
📋 第一步 - 技术文档摘要：
智能家居控制系统主要包含以下核心组件：
• 中央控制器：负责设备协调和数据处理
• 传感器网络：环境监测和状态反馈  
• 执行器模块：设备控制和动作执行
• 用户界面：手机APP和语音控制
• 云端服务：数据存储和远程访问

🎨 第二步 - 系统架构图生成：
- 主题：智能家居系统架构图
- 风格：技术示意图
- 尺寸：1280x720 (横向)
✅ 技术文档和架构图都已生成完成！
```

### 复杂查询处理
```text
用户输入：我需要开发一个Python爬虫抓取新闻，然后翻译成英文，最后生成摘要
AI回答：
💻 第一步 - Python爬虫代码：
```python
import requests
from bs4 import BeautifulSoup
import json

def news_crawler(url):
    """新闻爬虫函数"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取标题和内容
        title = soup.find('title').text if soup.find('title') else '无标题'
        paragraphs = soup.find_all('p')
        content = ' '.join([p.text for p in paragraphs[:5]])  # 前5段
        
        return {
            'title': title,
            'content': content,
            'url': url
        }
    except Exception as e:
        print(f"爬取失败: {e}")
        return None

# 使用示例
news_data = news_crawler('https://example-news-site.com/article/123')
print(json.dumps(news_data, ensure_ascii=False, indent=2))
```

🌍 第二步 - 内容翻译处理：
爬取的中文新闻将通过MCP翻译服务转换为英文...

✍️ 第三步 - 智能摘要生成：  
使用MCP文本生成服务，将英文新闻内容生成简洁摘要...

✅ 完整新闻处理流程代码已生成！
```

## 🛠️ 实用命令

### 系统命令
```text
# 退出程序
用户输入：退出
AI回答：👋 感谢使用，对话记忆已自动保存！

# 清空对话记忆
用户输入：清空记忆  
AI回答：✅ 已清空所有对话记忆（含本地持久化文件）

# 筛选日志
用户输入：筛选日志 ERROR
AI回答：✅ 已筛选ERROR级别日志，保存到 ./filtered_logs/filtered_error_20250925.txt
```

### 记忆管理
```text
# 查看当前对话状态
对话记忆摘要显示：
・总轮数：15 轮 | 令牌占用：850/1000
・剩余容量：150 tokens

# 自动记忆优化
当令牌接近上限时，系统会自动压缩早期对话，保留重要上下文
```

## 📝 配置说明

### 环境变量设置 (.env 文件)
```env
# MCP服务相关
E2B_API_KEY=your_e2b_api_key
DOUBAO_API_KEY=your_doubao_api_key  
DASHSCOPE_API_KEY=your_dashscope_api_key
UNREAL_MCP_TOKEN=UE-MCP-Server-Token:your_token

# Ollama本地模型
OLLAMA_BASE_URL=http://127.0.0.1:11434

# Qdrant向量数据库
MILVUS_URL=http://127.0.0.1:19530
```

### 服务启动检查
```bash
# 1. 检查Ollama服务  
curl http://127.0.0.1:11434/api/tags

# 2. 检查Qdrant服务（可选）
curl http://127.0.0.1:19530/health

# 3. 验证Node.js和MCP包
npm list -g @mcpservers/ragdocs @e2b/mcp-server
```

## 🚨 常见问题解决

### MCP服务连接问题
```text
❌ 问题：MCP服务连接失败
✅ 解决：
1. 检查网络连接
2. 验证API密钥是否正确
3. 确认服务端点是否可访问
4. 查看日志文件获取详细错误信息
```

### 文档检索无结果
```text
❌ 问题：RAG检索返回空结果  
✅ 解决：
1. 确认 ai_resources/rag_docs/ 目录有文档
2. 检查Qdrant服务是否运行
3. 验证文档格式是否支持 (PDF/TXT/MD等)
4. 调整检索阈值参数
```

### 语音合成失败
```text
❌ 问题：语音合成无响应
✅ 解决：
1. 检查Edge TTS服务状态
2. 验证音色名称是否正确
3. 确认文本长度在限制范围内
4. 检查网络连接稳定性
```

---

> 💡 **提示**: 这个AI助手集成了多种MCP服务，可以处理文本、图像、语音、代码等多模态任务。通过组合使用不同功能，可以创建更复杂的工作流程。

> 🔧 **扩展**: 您可以在 `ai_resources/tool_config/mcp_config.json` 中自定义MCP服务参数，或添加新的服务端点。