import os
import json
import logging
import argparse
import sys
from dotenv import load_dotenv

load_dotenv()

MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")
MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://api.mimo.example.com/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "mimo-max")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


def validate_config():
    """启动前校验配置"""
    if not MIMO_API_KEY or MIMO_API_KEY == "your_mimo_api_key_here":
        logger.error("MIMO_API_KEY 未配置。请设置环境变量或修改 .env 文件。")
        sys.exit(1)
    logger.info(f"配置加载完成: MODEL={MODEL_NAME}, BASE_URL={MIMO_BASE_URL}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Auto-Issue-Resolver — 多 Agent 协作修复 GitHub Issue"
    )
    parser.add_argument(
        "--issue", "-i", type=str, default=None,
        help="Issue 文本内容，或包含 Issue 内容的文件路径"
    )
    parser.add_argument(
        "--sample", "-s", action="store_true",
        help="使用内置示例 Issue 运行演示"
    )
    return parser.parse_args()
