import asyncio
import random
import string
import re
from flask import Flask, jsonify, send_from_directory
from poke_env.player import RandomPlayer
from poke_env import AccountConfiguration, ServerConfiguration
from poke_env.data import GenData

app = Flask(__name__, static_folder="static")

my_server_config = ServerConfiguration(
    "ws://127.0.0.1:8000/showdown/websocket",
    "http://127.0.0.1:8000/action.php?"
)


def random_name():
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"Bot_{suffix}"


def extract_name(raw):
    """从 'p1a: Pikachu' 格式中提取名称"""
    if ":" in raw:
        return raw.split(":")[1].strip()
    return raw


def normalize(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


GEN_DATA = GenData.from_gen(9)


def get_types(species_key):
    """从 pokedex 获取宝可梦属性"""
    entry = GEN_DATA.pokedex.get(species_key, {})
    return entry.get("types", [])


def parse_battle(battle):
    """将对战数据解析为结构化 JSON"""
    result = {
        "battle_tag": battle.battle_tag,
        "team": [],
        "opponent_team": [],
        "turns": [],
        "winner": None,
    }

    for pokemon in battle.team.values():
        key = normalize(pokemon.species)
        result["team"].append({
            "species": pokemon.species,
            "species_key": key,
            "level": pokemon.level,
            "types": get_types(key),
            "moves": [
                {"id": m.id, "key": normalize(m.id)}
                for m in pokemon.moves.values()
            ],
        })

    for pokemon in battle.opponent_team.values():
        key = normalize(pokemon.species)
        result["opponent_team"].append({
            "species": pokemon.species,
            "species_key": key,
            "level": pokemon.level,
            "types": get_types(key),
            "moves": [
                {"id": m.id, "key": normalize(m.id)}
                for m in pokemon.moves.values()
            ],
        })

    current_turn = {"number": 0, "events": []}

    for parts in battle._replay_data:
        if len(parts) < 2:
            continue
        t = parts[1]

        if t == "turn":
            if current_turn["events"]:
                result["turns"].append(current_turn)
            current_turn = {"number": int(parts[2]), "events": []}

        elif t == "move":
            user = extract_name(parts[2])
            move = parts[3]
            target = extract_name(parts[4]) if len(parts) > 4 and ":" in parts[4] else None
            current_turn["events"].append({
                "type": "move",
                "user": user,
                "user_key": normalize(user),
                "move": move,
                "move_key": normalize(move),
                "target": target,
                "target_key": normalize(target) if target else None,
            })

        elif t in ("switch", "drag"):
            who = extract_name(parts[2])
            details = parts[3] if len(parts) > 3 else ""
            current_turn["events"].append({
                "type": "switch",
                "pokemon": who,
                "pokemon_key": normalize(who),
                "details": details,
            })

        elif t == "-damage":
            who = extract_name(parts[2])
            current_turn["events"].append({
                "type": "damage",
                "pokemon": who,
                "pokemon_key": normalize(who),
                "hp": parts[3] if len(parts) > 3 else "???",
            })

        elif t == "-heal":
            who = extract_name(parts[2])
            current_turn["events"].append({
                "type": "heal",
                "pokemon": who,
                "pokemon_key": normalize(who),
                "hp": parts[3] if len(parts) > 3 else "???",
            })

        elif t == "faint":
            who = extract_name(parts[2])
            current_turn["events"].append({
                "type": "faint",
                "pokemon": who,
                "pokemon_key": normalize(who),
            })

        elif t == "-supereffective":
            current_turn["events"].append({"type": "supereffective"})

        elif t == "-resisted":
            current_turn["events"].append({"type": "resisted"})

        elif t == "-crit":
            current_turn["events"].append({"type": "crit"})

        elif t == "-status":
            who = extract_name(parts[2])
            current_turn["events"].append({
                "type": "status",
                "pokemon": who,
                "pokemon_key": normalize(who),
                "status": parts[3] if len(parts) > 3 else "",
            })

        elif t == "-boost":
            who = extract_name(parts[2])
            current_turn["events"].append({
                "type": "boost",
                "pokemon": who,
                "pokemon_key": normalize(who),
                "stat": parts[3] if len(parts) > 3 else "",
                "amount": parts[4] if len(parts) > 4 else "1",
            })

        elif t == "-unboost":
            who = extract_name(parts[2])
            current_turn["events"].append({
                "type": "unboost",
                "pokemon": who,
                "pokemon_key": normalize(who),
                "stat": parts[3] if len(parts) > 3 else "",
                "amount": parts[4] if len(parts) > 4 else "1",
            })

        elif t == "-weather":
            current_turn["events"].append({
                "type": "weather",
                "weather": parts[2] if len(parts) > 2 else "",
            })

        elif t == "win":
            result["winner"] = parts[2]

    if current_turn["events"]:
        result["turns"].append(current_turn)

    return result


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/battle", methods=["POST"])
def run_battle():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(_run_battle())
        return jsonify(result)
    finally:
        loop.close()


async def _run_battle():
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

    battle = list(player_1.battles.values())[0]
    data = parse_battle(battle)
    data["p1_wins"] = player_1.n_won_battles
    data["p2_wins"] = player_2.n_won_battles
    return data


if __name__ == "__main__":
    app.run(debug=True, port=5000)
