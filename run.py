"""Auto-Issue-Resolver 入口"""
from config import validate_config, parse_args
from main import process_issue, load_issue, SAMPLE_ISSUE


def main():
    validate_config()
    args = parse_args()

    if args.sample:
        print("📋 使用内置示例 Issue 运行演示...")
        issue = SAMPLE_ISSUE
    elif args.issue:
        issue = load_issue(args.issue)
    else:
        print("请提供 Issue 内容: python run.py --issue \"...\"  或  python run.py --sample")
        print("更多帮助: python run.py --help")
        return

    result = process_issue(issue)
    if result["status"] == "completed":
        print("\n🎉 处理完成！可将上方 [修复 Agent] 输出的代码直接用于 PR。")


if __name__ == "__main__":
    main()
