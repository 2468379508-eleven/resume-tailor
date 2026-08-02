import streamlit as st
import openai

# ---------- 页面配置 ----------
st.set_page_config(page_title="AI简历定制助手", page_icon="📄")
st.title("📄 AI简历定制助手")
st.caption("根据目标公司和JD，一键定制你的简历")

# ---------- 侧边栏：API配置 ----------
with st.sidebar:
    st.header("⚙️ 配置")
    api_key = st.text_input("请输入你的 API Key", type="password", 
                            placeholder="sk-...")
    api_base = st.text_input("API Base URL (可选)", 
                             placeholder="https://api.deepseek.com/v1")
    model_name = st.selectbox("选择模型", ["deepseek-chat", "gpt-4o-mini", "gpt-4o"])
    
    st.divider()
    st.caption("💡 推荐使用 DeepSeek，新用户送 500万 tokens")
    st.caption("获取 Key: platform.deepseek.com")

# ---------- 主界面三栏布局 ----------
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📌 你的原始简历")
    original_resume = st.text_area(
        "粘贴你的简历内容",
        placeholder="示例：\n- 负责XX平台后端开发，使用Python/Django\n- 主导了XX优化，QPS提升30%\n- ...",
        height=300
    )
    
    st.subheader("🏢 目标公司背景（BG）")
    company_bg = st.text_area(
        "粘贴公司的业务、文化、技术栈等信息",
        placeholder="示例：\n字节跳动，TikTok商业化部门，Go语言为主，重视数据驱动...",
        height=150
    )

with col2:
    st.subheader("📋 招聘信息（JD）")
    job_description = st.text_area(
        "粘贴岗位描述和要求",
        placeholder="示例：\n岗位：资深后端工程师\n要求：\n1. 5年以上Go开发经验\n2. 有高并发系统经验\n3. 熟悉微服务架构...",
        height=300
    )
    
    st.subheader("🎯 定制方向")
    tailor_focus = st.selectbox(
        "你希望重点突出什么？",
        ["技术匹配度", "业务经验匹配", "软技能 & 领导力", "综合优化（默认）"]
    )

# ---------- 核心逻辑 ----------
def tailor_resume(resume, bg, jd, focus, api_key, base_url, model):
    focus_prompts = {
        "技术匹配度": "重点突出候选人的技术栈与JD要求的匹配度，强调具体技术细节和项目中的技术难点。",
        "业务经验匹配": "重点突出候选人在类似业务领域的经验，用业务语言（DAU、GMV、转化率等）量化成果。",
        "软技能 & 领导力": "重点突出候选人的沟通、协作、带团队、推动项目落地的能力。",
        "综合优化（默认）": "全面优化，让简历整体更匹配岗位，既体现技术也体现业务价值。"
    }
    
    system_prompt = f"""
你是一位专业的职业发展顾问和简历优化专家，精通各大厂的招聘偏好。

你的任务：根据目标公司的背景（BG）和具体的招聘信息（JD），对用户的原始简历进行精准定制改写。

【改写原则】
1. 不要凭空捏造经历，严格基于用户提供的原始简历内容
2. 把原始经历用更贴合JD关键词的语言重新表述
3. 量化成果（数据、百分比、规模等）要保留，不要丢失
4. 如果原始简历缺少JD要求的某项技能，不要造假，但可以弱化不相关的部分
5. 输出格式保持清晰，用bullet points或段落皆可

【本次定制方向】{focus_prompts.get(focus, focus_prompts["综合优化（默认）"])}

请输出改写后的完整简历正文，不要加任何额外解释。
"""
    
    user_content = f"""
【目标公司背景】
{bg}

【招聘信息】
{jd}

【我的原始简历】
{resume}

请帮我输出定制后的简历。
"""
    
    client = openai.OpenAI(
        api_key=api_key,
        base_url=base_url if base_url else None
    )
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.4,
    )
    
    return response.choices[0].message.content

# ---------- 按钮 ----------
st.divider()

if st.button("🚀 一键定制简历", type="primary", use_container_width=True):
    if not api_key:
        st.error("❌ 请先在侧边栏输入你的 API Key")
    elif not original_resume.strip():
        st.error("❌ 请粘贴你的原始简历")
    elif not job_description.strip():
        st.error("❌ 请粘贴招聘信息（JD）")
    else:
        with st.spinner("🤖 AI正在根据目标公司定制你的简历..."):
            try:
                result = tailor_resume(
                    resume=original_resume,
                    bg=company_bg if company_bg.strip() else "（未提供）",
                    jd=job_description,
                    focus=tailor_focus,
                    api_key=api_key,
                    base_url=api_base if api_base.strip() else None,
                    model=model_name
                )
                
                st.success("✅ 定制完成！")
                st.text_area("📝 定制版简历", value=result, height=400)
                
                st.download_button(
                    label="📥 下载为文本文件",
                    data=result,
                    file_name="customized_resume.txt",
                    mime="text/plain"
                )
                
            except Exception as e:
                st.error(f"❌ 出错了：{e}")

# ---------- 使用说明 ----------
with st.expander("📖 使用说明"):
    st.markdown("""
    ### 怎么用？
    1. 准备好：你的简历、公司介绍、招聘JD
    2. 在侧边栏填入 API Key
    3. 点击「一键定制简历」
    
    ### 推荐用 DeepSeek
    - 新用户送 500万 tokens，几乎免费
    - 地址：platform.deepseek.com
    """)
