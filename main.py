import json
import logging
from openai import OpenAI
import config

logger = logging.getLogger(__name__)

client = OpenAI(
    api_key=config.MIMO_API_KEY,
    base_url=config.MIMO_BASE_URL
)


def ask_mimo_agent(role_prompt, user_content, agent_name="Agent"):
    """通用 Agent 调用，带重试机制"""
    logger.info(f"[{agent_name}] 开始推理...")
    last_error = None

    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=[
                    {"role": "system", "content": role_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=config.TEMPERATURE,
                max_tokens=config.MAX_TOKENS
            )
            result = response.choices[0].message.content
            logger.info(f"[{agent_name}] 推理完成 (尝试 {attempt})")
            return result
        except Exception as e:
            last_error = e
            logger.warning(f"[{agent_name}] 第 {attempt} 次调用失败: {e}")
            if attempt < config.MAX_RETRIES:
                delay = 2 ** attempt
                logger.info(f"等待 {delay}s 后重试...")
                import time
                time.sleep(delay)

    logger.error(f"[{agent_name}] 所有重试均失败: {last_error}")
    return json.dumps({"error": str(last_error)})


def triage_agent(issue_content):
    """分诊 Agent — 判断 Issue 是否有效并分类"""
    print("\n" + "=" * 60)
    print("▶ 启动 [分诊 Agent] — Triage")
    print("=" * 60)
    sys_prompt = (
        "你是一个资深的开源项目维护者。请分析用户提交的Issue，"
        "判断其是否是有效的Bug或Feature请求。如果是无意义的抱怨或信息严重缺失，请拒绝。"
        '严格输出JSON格式，不要包含其他文字：\n'
        '{"status": "valid"|"invalid", "category": "bug"|"feature"|"docs"|"question", '
        '"reason": "判断理由", "severity": "high"|"medium"|"low"}'
    )
    return ask_mimo_agent(sys_prompt, issue_content, agent_name="Triage")


def parse_triage_result(raw_result):
    """安全解析分诊 JSON 结果"""
    try:
        result = json.loads(raw_result)
        return result
    except json.JSONDecodeError:
        # 尝试从文本中提取 JSON
        import re
        match = re.search(r'\{[^{}]*\}', raw_result, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
    return {"status": "invalid", "category": "unknown", "reason": "无法解析分诊结果", "severity": "low"}


def diagnosis_agent(issue_content, triage_result):
    """探路 Agent — 定位问题代码"""
    print("\n" + "=" * 60)
    print("▶ 启动 [探路 Agent] — Diagnosis")
    print("=" * 60)
    sys_prompt = (
        "你是一个资深架构师Agent。基于分诊结果和Issue内容，"
        "请进行详细的长链推理：\n"
        "1. 分析可能的根因\n"
        "2. 推断出错的代码模块/文件路径\n"
        "3. 给出具体的解决思路\n"
        "请输出结构化的诊断报告。"
    )
    triage_summary = json.dumps(triage_result, ensure_ascii=False) if isinstance(triage_result, dict) else str(triage_result)
    prompt = (
        f"Issue内容:\n{issue_content}\n\n"
        f"分诊结果:\n{triage_summary}\n\n"
        f"请进行深度逻辑推理，定位可能的问题点。"
    )
    return ask_mimo_agent(sys_prompt, prompt, agent_name="Diagnosis")


def fix_agent(issue_content, diagnosis_result):
    """修复 Agent — 生成修复代码和测试"""
    print("\n" + "=" * 60)
    print("▶ 启动 [修复 Agent] — Fix")
    print("=" * 60)
    sys_prompt = (
        "你是一个高级开发工程师Agent。请根据架构师的诊断报告，"
        "完成以下任务：\n"
        "1. 输出修复该Issue的具体代码（用markdown代码块包裹）\n"
        "2. 编写配套的单元测试代码（用markdown代码块包裹）\n"
        "3. 给出修复后的验证步骤"
    )
    prompt = (
        f"Issue内容:\n{issue_content}\n\n"
        f"诊断报告:\n{diagnosis_result}\n\n"
        f"请编写修复代码和测试。"
    )
    return ask_mimo_agent(sys_prompt, prompt, agent_name="Fix")


def process_issue(issue_text):
    """主控工作流 — 多 Agent 协同 + 长链推理"""
    print("\n" + "█" * 60)
    print("█  Auto-Issue-Resolver — 多 Agent 协作工作流启动")
    print("█" * 60)
    logger.info(f"Issue 长度: {len(issue_text)} 字符")

    # 1. 分诊
    triage_raw = triage_agent(issue_text)
    triage_result = parse_triage_result(triage_raw)
    print(f"\n📋 [分诊结果] 状态={triage_result.get('status')}, "
          f"分类={triage_result.get('category')}, "
          f"严重程度={triage_result.get('severity')}")
    print(f"   理由: {triage_result.get('reason', '无')}")

    if triage_result.get("status") != "valid":
        print(f"\n❌ Issue 被判定为无效 ({triage_result.get('reason')})，流程终止。")
        return {"status": "rejected", "triage": triage_result}

    # 2. 定位诊断
    diagnosis_raw = diagnosis_agent(issue_text, triage_result)
    print(f"\n🔍 [诊断报告]:\n{diagnosis_raw[:500]}{'...' if len(diagnosis_raw) > 500 else ''}")

    # 3. 编写代码修复
    fix_raw = fix_agent(issue_text, diagnosis_raw)
    print(f"\n🔧 [修复代码与 PR 草案]:\n{fix_raw[:500]}{'...' if len(fix_raw) > 500 else ''}")

    print("\n" + "=" * 60)
    print("✅ 多 Agent 协作工作流执行完毕")
    print("=" * 60)

    return {
        "status": "completed",
        "triage": triage_result,
        "diagnosis": diagnosis_raw,
        "fix": fix_raw
    }


def load_issue(path_or_text):
    """智能加载 Issue：如果是文件路径则读取文件，否则直接返回文本"""
    import os
    if os.path.isfile(path_or_text):
        logger.info(f"从文件读取 Issue: {path_or_text}")
        with open(path_or_text, "r", encoding="utf-8") as f:
            return f.read()
    return path_or_text


SAMPLE_ISSUE = """
标题：在处理大文件时，数据清洗模块抛出 MemoryError
描述：当我尝试导入一个 5GB 的 CSV 文件到清洗流时，
程序在 `data_cleaner.py` 的 `load_and_process` 函数中崩溃，
提示内存溢出。希望能流式处理或者分块读取。
""".strip()
