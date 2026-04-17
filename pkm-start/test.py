import asyncio
import random
import string
from poke_env.player import RandomPlayer
from poke_env import AccountConfiguration, ServerConfiguration


def random_name():
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"Bot_{suffix}"


my_server_config = ServerConfiguration(
    "ws://127.0.0.1:8000/showdown/websocket",
    "http://127.0.0.1:8000/action.php?"
)


def print_battle_log(battle):
    """解析并打印对战过程"""
    print("=" * 60)
    print(f"对战: {battle.battle_tag}")
    print("=" * 60)

    # 打印双方阵容
    print("\n--- 我方阵容 ---")
    for pokemon in battle.team.values():
        moves = ", ".join(m.id for m in pokemon.moves.values())
        print(f"  {pokemon.species} Lv.{pokemon.level} | {moves}")

    print("\n--- 对手阵容 ---")
    for pokemon in battle.opponent_team.values():
        moves = ", ".join(m.id for m in pokemon.moves.values())
        print(f"  {pokemon.species} Lv.{pokemon.level} | {moves}")

    # 解析回放数据，打印每回合操作
    print("\n--- 对战过程 ---")
    for parts in battle._replay_data:
        if len(parts) < 2:
            continue
        t = parts[1]

        if t == "turn":
            print(f"\n====== 回合 {parts[2]} ======")

        elif t == "move":
            user = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            move = parts[3]
            target = ""
            if len(parts) > 4 and ":" in parts[4]:
                target = parts[4].split(":")[1].strip()
            line = f"  {user} used {move}"
            if target:
                line += f" -> {target}"
            print(line)

        elif t in ("switch", "drag"):
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who} switched in! ({parts[3]})")

        elif t == "-damage":
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who} HP: {parts[3]}")

        elif t == "-heal":
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who} healed to HP: {parts[3]}")

        elif t == "faint":
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who} fainted!")

        elif t == "-supereffective":
            print(f"  效果拔群!")

        elif t == "-resisted":
            print(f"  效果不理想...")

        elif t == "-crit":
            print(f"  击中要害!")

        elif t == "-status":
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who} is now {parts[3]}!")

        elif t == "-boost":
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who}'s {parts[3]} rose by {parts[4]}!")

        elif t == "-unboost":
            who = parts[2].split(":")[1].strip() if ":" in parts[2] else parts[2]
            print(f"  {who}'s {parts[3]} fell by {parts[4]}!")

        elif t == "-weather":
            print(f"  天气: {tr_weather(parts[2])}")

        elif t == "win":
            print(f"\n{'=' * 60}")
            print(f"胜者: {parts[2]}")
            print("=" * 60)


async def main():
    player_1 = RandomPlayer(
        account_configuration=AccountConfiguration(random_name(), None),
        battle_format="gen9randombattle",
        max_concurrent_battles=1,
        server_configuration=my_server_config,
    )
    player_2 = RandomPlayer(
        account_configuration=AccountConfiguration(random_name(), None),
        battle_format="gen9randombattle",
        max_concurrent_battles=1,
        server_configuration=my_server_config,
    )
    await player_1.battle_against(player_2, n_battles=1)

    print(f"Player 1 胜场: {player_1.n_won_battles}")
    print(f"Player 2 胜场: {player_2.n_won_battles}")

    battle = list(player_1.battles.values())[0]
    print_battle_log(battle)


if __name__ == "__main__":
    asyncio.run(main())
