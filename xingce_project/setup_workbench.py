#!/usr/bin/env python3
"""Repeatable first-run setup; never replaces releases or personal records."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(command, cwd=ROOT):
    print('+ ' + ' '.join(map(str, command)), flush=True)
    subprocess.run(list(map(str, command)), cwd=cwd, check=True)


def setup(args):
    if sys.version_info < (3, 12):
        raise ValueError('需要 Python 3.12 或更新版本；推荐已验证的 Python 3.12。')
    if args.import_zip and not args.trusted_content:
        raise ValueError('导入前须加 --trusted-content，确认这是你信任的完整私有内容 ZIP。')
    if args.import_zip and not args.import_zip.is_file():
        raise ValueError('找不到内容 ZIP：' + str(args.import_zip))
    frontend = ROOT / 'apps/workbench/frontend'
    # Check build prerequisites before installing anything. Node is unnecessary
    # when a trusted prebuilt dist is reused explicitly.
    if not args.use_existing_dist:
        node = shutil.which('node')
        if not node:
            raise ValueError('缺少 Node.js。请安装 Node.js 24 LTS（含 npm），重新打开终端后重试。')
        npm_cli = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
        if not npm_cli:
            raise ValueError('缺少 npm。请修复 Node.js 安装并重新打开终端。')
        # npm.cmd must not be passed via a shell with untrusted interpolated args.
        # Invoke the JS CLI with Node directly on Windows.
        if os.name == 'nt':
            cli = Path(npm_cli).parent / 'node_modules/npm/bin/npm-cli.js'
            if not cli.is_file():
                raise ValueError('未找到 npm-cli.js；请安装官方 Node.js 24 LTS。')
            npm = [node, str(cli)]
        else:
            npm = [npm_cli]
    elif not (frontend / 'dist/index.html').is_file():
        raise ValueError('没有可复用的 dist/index.html；去掉 --use-existing-dist 重新构建。')
    python = ROOT / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not python.is_file():
        if (ROOT / '.venv').exists():
            raise ValueError('.venv 不完整或来自其他操作系统。请将它重命名后重试；不要移动 releases 或 userdata。')
        run([sys.executable, '-m', 'venv', str(ROOT / '.venv')])
    run([python, '-m', 'pip', 'install', '-r', ROOT / 'apps/workbench/backend/requirements.txt'])
    if not args.use_existing_dist:
        run(npm + ['ci', '--no-audit', '--no-fund', '--cache', str(ROOT / '.npm-cache')], frontend)
        run(npm + ['run', 'build'], frontend)
    command = [python, ROOT / 'start_workbench.py', '--check']
    if args.import_zip:
        command += ['--import-zip', args.import_zip.resolve(), '--trusted-content']
    run(command)
    print('安装和内容校验完成。Windows 双击 start.cmd；macOS/Linux 运行 ./start.sh。')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description='安装行测工作台；保留已有内容和个人记录')
    parser.add_argument('--import-zip', type=Path, help='可信完整内容 ZIP（不是分卷 ZIP）')
    parser.add_argument('--trusted-content', action='store_true')
    parser.add_argument('--use-existing-dist', action='store_true', help='显式复用已有可信前端构建，不需要 Node')
    args = parser.parse_args(argv)
    try:
        return setup(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print('安装尚未完成：' + str(exc), file=sys.stderr)
        print('修复上述问题后可重复运行；已有 releases 和 userdata 不会被安装步骤删除。', file=sys.stderr)
        print('内容缺失：请查看 QUICKSTART.md；分卷须先完整组装，不能逐卷导入。', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
