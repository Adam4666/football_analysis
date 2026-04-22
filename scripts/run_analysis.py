"""
快速分析脚本 — 入口点
用法：python scripts/run_analysis.py --match_id 3788741 --team "Barcelona"
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from football_analysis.data import load_events, load_passes, load_shots, list_competitions
from football_analysis.metrics import calculate_xg, xg_summary, calculate_ppda
from football_analysis.viz import pass_map, shot_map, heatmap, pass_network
from football_analysis.utils import validate_events


def main(match_id: int, team: str, output_dir: str = "data/outputs"):
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n{'='*50}")
    print(f"  比赛 ID: {match_id}  |  分析球队: {team}")
    print(f"{'='*50}")

    # 1. 加载数据
    print("\n[1/5] 加载比赛事件...")
    events = load_events(match_id)
    print(f"  共 {len(events)} 条事件")

    # 2. 数据质量检测
    print("\n[2/5] 数据质量检测...")
    report = validate_events(events)
    print(f"  球队: {report['teams']}")
    print(f"  缺失位置: {report['missing_location']} 条")
    print(f"  越界坐标: {report.get('out_of_bounds_locations', 0)} 条")

    # 3. 指标计算
    print("\n[3/5] 计算核心指标...")
    shots = load_shots(match_id, team=team)
    shots = calculate_xg(shots)
    summary = xg_summary(shots)
    ppda = calculate_ppda(events, team)

    print(f"\n  ── {team} 指标汇总 ──")
    print(f"  射门数:     {summary['total_shots']}")
    print(f"  总 xG:      {summary['total_xg']}")
    print(f"  进球数:     {summary['goals']}")
    print(f"  xG 超额:    {summary['xg_overperformance']:+.3f}")
    print(f"  PPDA:       {ppda['ppda']}")

    # 4. 生成图表
    print("\n[4/5] 生成图表...")
    passes = load_passes(match_id, team=team)

    pass_map(passes, team, save_path=f"{output_dir}/pass_map.png")
    shot_map(shots, team, save_path=f"{output_dir}/shot_map.png")
    heatmap(events, team, save_path=f"{output_dir}/heatmap.png")
    pass_network(passes, team, save_path=f"{output_dir}/pass_network.png")
    print(f"  图表已保存到 {output_dir}/")

    print("\n[5/5] 分析完成 ✓")
    return summary, ppda


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="足球比赛快速分析")
    parser.add_argument("--match_id", type=int, default=3788741, help="StatsBomb 比赛 ID")
    parser.add_argument("--team", type=str, default="Barcelona", help="球队名称")
    parser.add_argument("--output_dir", type=str, default="data/outputs", help="图表输出目录")
    args = parser.parse_args()

    main(args.match_id, args.team, args.output_dir)
