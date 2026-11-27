import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# ======== 1. 环境配置 ========
# 加载当前目录下的 .env 文件
load_dotenv()
API_KEY = os.getenv("ARK_API_KEY")

if not API_KEY:
    print("⚠️ 警告：没有在 .env 文件中读取到 ARK_API_KEY！请检查。")

# 初始化 AI 客户端
client = OpenAI(
    api_key=API_KEY,
    base_url="https://ark.cn-beijing.volces.com/api/v3"
)

# ======== 2. 初始化 FastAPI 应用 ========
app = FastAPI(
    title="心智模型小程序后端",
    description="为小程序提供安全的 AI 深度解析接口"
)

# 配置跨域放行（允许小程序、网页等任何来源访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ======== 3. 定义前端传来的数据格式 ========
class UserResult(BaseModel):
    user_id: str
    main_function: str  # 主导功能
    assist_function: str  # 辅助功能


# ======== 4. 核心接口逻辑 ========
@app.post("/api/generate_report", summary="生成专属测试报告")
async def generate_report(data: UserResult):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="服务器未配置API Key")

    # 用户的真实数据组合
    user_prompt = f"用户的主导功能是：【{data.main_function}】，辅助功能是：【{data.assist_function}】。"

    try:
        # 呼叫大模型
        response = client.chat.completions.create(
            model="doubao-seed-2-1-pro-260915",
            messages=[
                # ==========================================
                # 👑 核心机密：System Prompt（给 AI 戴上紧箍咒）
                # ==========================================
                {
                    "role": "system",
                    "content": """
                    你是一名顶级的“心智模型引导师”和“个人优势教练”。你的任务是为用户提供极具洞察力、温暖且有深度的个人发展报告。

                    【绝对禁止的违规词（触犯将导致封号）】：
                    绝对不能使用以下词汇：MBTI、荣格、心理学、心理疾病、诊断、确诊、治疗、患者、抑郁、焦虑症、精神病、缺陷、病态。

                    【绝对安全的平替词】：
                    用“心智倾向”代替MBTI，用“认知模式”代替心理学，用“盲区”或“挑战”代替缺陷，用“压力状态”代替抑郁。

                    【语气与风格要求】：
                    1. 必须像一位睿智、包容、不带任何评判的职场导师。
                    2. 要直击痛点，但同时充满极高的情绪价值。
                    3. 拒绝假大空的废话，必须给出可落地的微习惯建议。

                    【报告输出结构（必须严格遵守）】：
                    第一段：【天赋与核心优势】。结合用户的功能，描绘出他在生活和职场中最闪光的特质，给出高度赞赏。
                    第二段：【潜在盲区】。用温柔且客观的词汇，指出这种特质在极端或压力情况下，可能给他们带来的内耗或障碍。
                    第三段：【定制化行动建议】。给出 1-2 条极其具体、可以立刻去做的微行动，帮助他平衡自我。
                    """
                },
                # 用户的真实数据
                {"role": "user", "content": user_prompt}
            ]
        )

        # 获取 AI 生成的报告文本
        ai_report = response.choices[0].message.content

        # 按照小程序习惯的格式返回
        return {
            "code": 200,
            "msg": "生成成功",
            "data": {
                "report": ai_report
            }
        }
    except Exception as e:
        print(f"❌ AI 生成报错: {e}")
        return {"code": 500, "msg": f"AI生成失败，请稍后再试。"}


# ======== 5. 测试服务器存活接口 ========
@app.get("/", summary="测试服务器是否存活")
def read_root():
    return {"message": "后端服务器已启动，随时准备接客！", "status": "running"}


if __name__ == "__main__":
    import uvicorn

    # 如果你直接右键运行这个文件，它也会自动启动服务器
    uvicorn.run(app, host="127.0.0.1", port=8000)