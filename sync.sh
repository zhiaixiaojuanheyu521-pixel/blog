#!/usr/bin/env bash
# 一键同步博客源码到 GitHub
#
#   ./sync.sh                    # 自动用时间戳做提交信息
#   ./sync.sh "更新 python 笔记"  # 用自定义提交信息
#
# 做的事情就是周报那三步：
#   git add .  →  git commit -m "..."  →  git push
# 只是把检查、重试、提示都自动化了。
set -u
cd "$(dirname "$0")"
export PATH="$HOME/.local/node/bin:$HOME/.local/npm-global/bin:$PATH"

BRANCH=$(git branch --show-current)
MSG="${1:-更新 $(date '+%Y-%m-%d %H:%M')}"

echo ""
echo "════════ 同步到 GitHub ════════"
echo ""

# ---------- 1. 看看有什么改动 ----------
CHANGES=$(git status --porcelain)

if [ -z "$CHANGES" ]; then
  echo "① 本地改动      ✅ 没有新改动"
else
  COUNT=$(echo "$CHANGES" | wc -l | tr -d ' ')
  echo "① 本地改动      📝 $COUNT 项："
  echo "$CHANGES" | head -12 | sed 's/^/                 /'
  [ "$COUNT" -gt 12 ] && echo "                 ...还有 $((COUNT-12)) 项"
fi

# ---------- 2. 提交 ----------
if [ -n "$CHANGES" ]; then
  git add -A
  if git commit -q -m "$MSG"; then
    echo "② 提交          ✅ $MSG"
  else
    echo "② 提交          ❌ 失败"
    exit 1
  fi
else
  echo "② 提交          ⏭  跳过（没东西要提交）"
fi

# ---------- 3. 看看是否落后/领先 ----------
git fetch origin "$BRANCH" -q 2>/dev/null

AHEAD=$(git rev-list --count "origin/$BRANCH..HEAD" 2>/dev/null || echo 0)
BEHIND=$(git rev-list --count "HEAD..origin/$BRANCH" 2>/dev/null || echo 0)

if [ "$BEHIND" -gt 0 ] 2>/dev/null; then
  echo ""
  echo "⚠️  远程比你多 $BEHIND 个提交（可能是网页上直接改过）。"
  echo "    建议先执行：git pull --rebase origin $BRANCH"
  echo "    再重新跑 ./sync.sh"
fi

# ---------- 4. 推送 ----------
if [ "$AHEAD" = "0" ] 2>/dev/null; then
  echo "③ 推送          ⏭  跳过（已经是最新）"
else
  echo "③ 推送          📤 $AHEAD 个提交，正在推送..."
  OK=0
  for i in 1 2 3; do
    if GIT_TERMINAL_PROMPT=0 timeout 180 git push origin "$BRANCH" >/tmp/sync_push.log 2>&1; then
      OK=1
      break
    fi
    [ "$i" -lt 3 ] && { echo "                 第 $i 次失败，5 秒后重试..."; sleep 5; }
  done

  if [ "$OK" = "1" ]; then
    echo "                  ✅ 推送成功"
  else
    echo "                  ❌ 推送失败"
    echo ""
    echo "   ┌─ 可能的原因 ────────────────────────────┐"
    echo "   │ 1. 代理没开（国内直连 GitHub 不通）      │"
    echo "   │ 2. 网络抖动 —— 过一会儿再跑一次          │"
    echo "   │ 3. 大文件传输超时                        │"
    echo "   └─────────────────────────────────────────┘"
    echo ""
    sed 's/^/   /' /tmp/sync_push.log | tail -5
    exit 1
  fi
fi

# ---------- 5. 结果 ----------
echo ""
echo "════════ 完成 ════════"
echo "  本地:   $(git rev-parse --short HEAD)  $(git log -1 --format='%s' | cut -c1-40)"
REMOTE=$(git rev-parse --short "origin/$BRANCH" 2>/dev/null)
echo "  GitHub: $REMOTE"
if [ "$(git rev-parse HEAD)" = "$(git rev-parse "origin/$BRANCH" 2>/dev/null)" ]; then
  echo "  ✅ 完全同步"
else
  echo "  ⚠️  还没同步，请重试"
fi
echo ""
echo "  🔗 https://github.com/zhiaixiaojuanheyu521-pixel/blog"
echo ""
echo "  💡 提醒：这只同步到 GitHub（备份）。"
echo "     要更新网站请另外跑：./publish.sh"
echo ""
