/**
 * i18n translation system
 * Supports: en (English), zh (Chinese)
 *
 * Pokemon/Moves/Abilities/Items translations are loaded from
 * /static/translations_extracted.json (generated from translations.ts)
 *
 * To extend: edit translations_extracted.json or re-run the extraction script.
 */

// UI labels (hardcoded, small set)
const UI_LABELS = {
  en: {
    title: "Pokemon Battle Viewer",
    startBattle: "Start Battle",
    running: "Battling...",
    myTeam: "My Team",
    opponentTeam: "Opponent Team",
    battleLog: "Battle Log",
    turn: "Turn",
    winner: "Winner",
    p1Wins: "Player 1 wins",
    p2Wins: "Player 2 wins",
    usedMove: "used",
    on: "on",
    switchedIn: "switched in!",
    fainted: "fainted!",
    hp: "HP",
    healedTo: "healed to",
    supereffective: "It's super effective!",
    resisted: "It's not very effective...",
    crit: "A critical hit!",
    statusAfflict: "is now",
    boostUp: "'s {stat} rose by {amount}!",
    boostDown: "'s {stat} fell by {amount}!",
    weather: "Weather",
    noBattle: "Click \"Start Battle\" to begin",
    ability: "Ability",
    item: "Item",
  },
  zh: {
    title: "宝可梦对战查看器",
    startBattle: "开始对战",
    running: "对战中...",
    myTeam: "我方阵容",
    opponentTeam: "对手阵容",
    battleLog: "对战过程",
    turn: "回合",
    winner: "胜者",
    p1Wins: "玩家1 胜场",
    p2Wins: "玩家2 胜场",
    usedMove: "使用了",
    on: "->",
    switchedIn: "上场!",
    fainted: "倒下了!",
    hp: "HP",
    healedTo: "恢复至",
    supereffective: "效果拔群!",
    resisted: "效果不理想...",
    crit: "击中要害!",
    statusAfflict: "陷入了",
    boostUp: "的 {stat} 提升了 {amount} 级!",
    boostDown: "的 {stat} 降低了 {amount} 级!",
    weather: "天气",
    noBattle: "点击「开始对战」来开始",
    ability: "特性",
    item: "道具",
  },
};

// Small dictionaries kept inline
const STATS_ZH = {
  atk: "攻击", def: "防御", spa: "特攻",
  spd: "特防", spe: "速度", accuracy: "命中", evasion: "闪避",
};

const STATUS_ZH = {
  brn: "灼伤", par: "麻痹", slp: "睡眠",
  frz: "冰冻", psn: "中毒", tox: "剧毒",
};

const WEATHER_ZH = {
  SunnyDay: "大晴天", RainDance: "下雨", Sandstorm: "沙暴",
  Hail: "冰雹", Snow: "下雪", none: "天气恢复正常",
};

// Large dictionaries loaded from JSON
let POKEMON_ZH = {};
let MOVES_ZH = {};
let ABILITIES_ZH = {};
let ITEMS_ZH = {};

// Current language
let currentLang = localStorage.getItem("pokemon-lang") || "zh";

function setLang(lang) {
  currentLang = lang;
  localStorage.setItem("pokemon-lang", lang);
}

// --- Translation functions ---

function t(key) {
  return UI_LABELS[currentLang]?.[key] || UI_LABELS.en[key] || key;
}

function tPokemon(key) {
  if (currentLang === "en") return key;
  return POKEMON_ZH[key] || key;
}

function tMove(key) {
  if (currentLang === "en") return key;
  return MOVES_ZH[key] || key;
}

function tStat(key) {
  if (currentLang === "en") return key;
  return STATS_ZH[key] || key;
}

function tStatus(key) {
  if (currentLang === "en") return key;
  return STATUS_ZH[key] || key;
}

function tWeather(key) {
  if (currentLang === "en") return key;
  return WEATHER_ZH[key] || key;
}

function tAbility(key) {
  if (currentLang === "en") return key;
  return ABILITIES_ZH[key] || key;
}

function tItem(key) {
  if (currentLang === "en") return key;
  return ITEMS_ZH[key] || key;
}

// --- Load translations JSON ---

let i18nReady = fetch("/static/translations_extracted.json")
  .then(r => r.json())
  .then(data => {
    POKEMON_ZH = data.pokemon || {};
    MOVES_ZH = data.moves || {};
    ABILITIES_ZH = data.abilities || {};
    ITEMS_ZH = data.items || {};
    console.log(
      `[i18n] Loaded: ${Object.keys(POKEMON_ZH).length} pokemon, ` +
      `${Object.keys(MOVES_ZH).length} moves, ` +
      `${Object.keys(ABILITIES_ZH).length} abilities, ` +
      `${Object.keys(ITEMS_ZH).length} items`
    );
  })
  .catch(err => {
    console.warn("[i18n] Failed to load translations_extracted.json:", err);
  });
