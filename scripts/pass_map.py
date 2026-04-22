from statsbombpy import sb
from mplsoccer import Pitch
import matplotlib.pyplot as plt


def draw_pass_map(match_id: int, team: str = None, save_path: str = None):
    """
    生成指定比赛的传球图

    参数:
        match_id:  StatsBomb 比赛 ID
        team:      球队名称；None 则自动取主队
        save_path: 图片保存路径；None 则只显示不保存
    """
    # 加载数据
    events = sb.events(match_id=match_id)
    passes = events[events["type"] == "Pass"].copy()

    # 拆分坐标
    passes["x"]     = passes["location"].apply(lambda loc: loc[0])
    passes["y"]     = passes["location"].apply(lambda loc: loc[1])
    passes["end_x"] = passes["pass_end_location"].apply(lambda loc: loc[0])
    passes["end_y"] = passes["pass_end_location"].apply(lambda loc: loc[1])

    # 默认取第一支出现的球队
    if team is None:
        team = passes["team"].iloc[0]

    team_passes = passes[passes["team"] == team]
    completed   = team_passes[team_passes["pass_outcome"].isna()]
    failed      = team_passes[team_passes["pass_outcome"].notna()]

    print(f"比赛 {match_id} | {team}")
    print(f"成功传球：{len(completed)}  失败传球：{len(failed)}")

    # 画球场
    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color="#0f1117",
        line_color="#ffffff"
    )
    fig, ax = pitch.draw(figsize=(12, 8))

    pitch.arrows(
        completed["x"], completed["y"],
        completed["end_x"], completed["end_y"],
        ax=ax, color="#1D9E75", alpha=0.6, width=1.5
    )
    pitch.arrows(
        failed["x"], failed["y"],
        failed["end_x"], failed["end_y"],
        ax=ax, color="#D85A30", alpha=0.4, width=1.0
    )

    ax.set_title(
        f"{team} — 传球图  (match {match_id})\n"
        f"成功：{len(completed)}  失败：{len(failed)}",
        color="white", fontsize=14, pad=10
    )

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        print(f"图已保存到 {save_path}")

    plt.show()
    return fig


if __name__ == "__main__":
    # 直接运行时的默认示例
    draw_pass_map(
        match_id=9924,
        team="Barcelona",
        save_path="/Users/aizegu/Desktop/桌面/pass_map.png"
    )
