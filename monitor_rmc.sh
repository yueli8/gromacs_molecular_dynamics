#!/bin/bash
TOTAL_NS=300
TOTAL_STEPS=150000000
LOG=md_300ns.log

while true; do
    clear
    echo "==== rmc6236 300ns 实时进度 ($(date '+%H:%M:%S')) ===="

    if [ ! -f "$LOG" ]; then
        echo "等待 $LOG 生成..."
        sleep 10
        continue
    fi

    # 只在 "Step Time" 表头之后取最后一条数据行
    line=$(awk '
        /^[[:space:]]*Step[[:space:]]+Time/ {flag=1; next}
        flag && /^[[:space:]]*[0-9]+[[:space:]]+[0-9]+\.[0-9]+/ {last=$0}
        END {print last}
    ' "$LOG")

    step=$(echo "$line" | awk '{print $1}')
    time_ps=$(echo "$line" | awk '{print $2}')

    if [ -z "$step" ] || [ "$step" -le 0 ]; then
        echo "正在读取日志..."
        sleep 10
        continue
    fi

    ns_done=$(awk -v t="$time_ps" 'BEGIN{printf "%.2f", t/1000}')
    pct=$(awk -v s="$step" -v T="$TOTAL_STEPS" 'BEGIN{printf "%.2f", s/T*100}')

    # 用 mdrun 进程已运行秒数算速度
    pid=$(pgrep -f "mdrun.*md_300ns" | head -1)
    perf=""
    wall_h=""
    if [ -n "$pid" ]; then
        etimes=$(ps -o etimes= -p "$pid" 2>/dev/null | tr -d ' ')
        if [ -n "$etimes" ] && [ "$etimes" -gt 0 ]; then
            wall_h=$(awk -v e="$etimes" 'BEGIN{printf "%.2f", e/3600}')
            perf=$(awk -v n="$ns_done" -v e="$etimes" 'BEGIN{
                if (e > 0) printf "%.1f", n/(e/86400)
            }')
        fi
    fi

    echo "当前步数: $step / $TOTAL_STEPS"
    echo "当前进度: ${pct}%  (已跑 ${ns_done} ns)"

    if [ -n "$perf" ] && awk -v p="$perf" 'BEGIN{exit !(p>0)}'; then
        remain_ns=$(awk -v n="$ns_done" -v T="$TOTAL_NS" 'BEGIN{printf "%.2f", T-n}')
        remain_h=$(awk -v p="$perf" -v r="$remain_ns" 'BEGIN{printf "%.2f", r/p*24}')
        remain_sec=$(awk -v h="$remain_h" 'BEGIN{printf "%d", h*3600}')
        eta=$(date -d "@$(( $(date +%s) + remain_sec ))" "+%Y-%m-%d %H:%M" 2>/dev/null)
        echo "已跑墙钟: ${wall_h} 小时"
        echo "当前速度: ~${perf} ns/day"
        echo "预计剩余: ${remain_h} 小时  (${remain_ns} ns)"
        echo "预计完成: ${eta:-计算失败}"
    else
        echo "未找到 mdrun 进程，速度未知（检查进程名是否为 md_300ns）"
    fi

    sleep 10
done
