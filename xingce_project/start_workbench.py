#!/usr/bin/env python3
"""Portable, loopback-only launcher. No provider credentials or Node required."""
import argparse
import json
import os
import sys
import zipfile
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Backend release-management endpoints import the canonical package name.
sys.path.insert(0, str(ROOT.parent))

def check_release(releases):
    from pipeline.release import digest, validate_release
    releases = Path(releases).resolve()
    pointer = json.loads((releases / 'current.json').read_text(encoding='utf-8'))
    version = pointer['version']
    if not version or Path(version).name != version or '\\' in version or version.startswith('.'):
        raise ValueError('Unsafe release version')
    path = (releases / pointer['path']).resolve()
    if path.parent != releases or path.name != version or path.is_symlink():
        raise ValueError('Release pointer escapes releases directory')
    if digest(path / 'manifest.json') != pointer.get('manifest_sha256'):
        raise ValueError('Current pointer manifest hash mismatch')
    manifest = validate_release(path)
    if manifest['version'] != version:
        raise ValueError('Manifest version differs from pointer')
    if not (ROOT / 'apps/workbench/frontend/dist/index.html').is_file():
        raise ValueError('Frontend missing; run npm ci && npm run build in apps/workbench/frontend (see README.md)')
    return manifest

def open_when_ready(server, port):
    url = f'http://127.0.0.1:{port}'
    for _ in range(100):
        if server.started:
            webbrowser.open(url)
            return
        if server.should_exit:
            return
        time.sleep(0.2)
    print('浏览器未自动打开；请在服务就绪后手动访问 ' + url)


def main():
    parser = argparse.ArgumentParser(description='行测私人学习工作台（仅本机访问）')
    parser.add_argument('--open-browser', action='store_true', help='服务就绪后打开默认浏览器')
    parser.add_argument('--diagnose', action='store_true', help='列出缺文件诊断，不创建个人数据')
    parser.add_argument('--import-zip', type=Path, help='导入可信私有内容ZIP，仅恢复releases当前版本，不覆盖已有版本')
    parser.add_argument('--trusted-content', action='store_true', help='确认导入包来自你信任的来源；哈希不是发行者签名')
    parser.add_argument('--check', action='store_true', help='校验内容包后退出，不启动服务、不创建个人数据')
    parser.add_argument('--releases', type=Path, default=ROOT / 'releases')
    parser.add_argument('--userdata', type=Path, default=ROOT / 'userdata')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('port must be in 1..65535')
    if args.diagnose:
        from content_setup import diagnose
        checks=diagnose(args.releases)
        print(json.dumps(checks,ensure_ascii=False,indent=2))
        return 0 if all(x['ok'] for x in checks) else 2
    if args.import_zip:
        if not args.trusted_content:parser.error('导入须显式 --trusted-content；仅使用可信私有包')
        from content_setup import import_zip
        try:print('已导入：'+import_zip(args.import_zip,args.releases))
        except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as exc:
            print('导入失败：'+str(exc),file=sys.stderr);return 2
    try:
        manifest = check_release(args.releases)
    except (OSError, ValueError, KeyError) as exc:
        print(f'数据校验失败：{exc}。请查看 QUICKSTART.md 或运行 --diagnose。', file=sys.stderr)
        return 2
    print(json.dumps({'release': manifest['version'], 'integrity': 'passed', 'counts': manifest['counts']}, ensure_ascii=False))
    if args.check:
        return 0
    os.environ['XINGCE_RELEASES'] = str(args.releases.resolve())
    os.environ['XINGCE_USERDATA'] = str(args.userdata.resolve())
    try:
        import uvicorn
        from xingce_project.apps.workbench.backend.app import app
    except ImportError as exc:
        print(f'缺少运行依赖：{exc}。请按 README.md 安装 requirements。', file=sys.stderr)
        return 3
    print(f'打开 http://127.0.0.1:{args.port} ；退出请按 Ctrl+C。')
    server = uvicorn.Server(uvicorn.Config(app, host='127.0.0.1', port=args.port, workers=1, reload=False))
    if args.open_browser:
        threading.Thread(target=open_when_ready, args=(server, args.port), daemon=True).start()
    server.run()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
