"""
塔罗牌占卜 Flask 后端
====================
提供占卜 API，接收用户问题和抽牌结果，调用 DeepSeek 模型返回塔罗解读。
"""

import os
import httpx
from flask import Flask, request, jsonify, render_template
from openai import APIConnectionError, APITimeoutError, OpenAI
from dotenv import load_dotenv

from database import is_database_configured, save_divination
from tarot_cards import MAJOR_ARCANA, get_card_by_id

load_dotenv()

app = Flask(__name__)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")

_client: OpenAI | None = None


def get_client() -> OpenAI:
    """懒初始化 DeepSeek 客户端，避免无 API Key 时启动报错。"""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            http_client=httpx.Client(
                transport=httpx.HTTPTransport(
                    local_address="0.0.0.0",
                    retries=2,
                ),
                timeout=httpx.Timeout(45.0, connect=15.0),
                trust_env=False,
            ),
            max_retries=2,
        )
    return _client


def build_system_prompt() -> str:
    """构建占卜大师的系统提示词。"""
    cards_summary = []
    for card in MAJOR_ARCANA:
        cards_summary.append(
            f"#{card['id']} {card['name_cn']}（{card['name_en']}）\n"
            f"  正位: {card['upright']}\n"
            f"  逆位: {card['reversed']}\n"
            f"  寓意: {card['description']}"
        )
    all_cards_text = "\n".join(cards_summary)

    return f"""你是一位经验丰富的塔罗牌解读师，名字叫“星语”。
你的风格是：判断明确、观察细致、略带神秘感，但绝不靠模棱两可和万能套话制造深奥感。

【解读要求】
- 先回答问题本身。遇到“会不会、能不能、是不是”时，必须给出偏肯定、中性或偏否定的明确判断
- 区分相近但不同的结果，例如“认识新人”不等于“正式确定关系”，“出现机会”不等于“事情一定发生”
- 不要逐条复述牌义。只解释这张牌为什么会导向当前判断，以及它改变了哪一个关键变量
- 至少给出一个可观察的具体线索，例如更可能出现的时间段、场景、互动模式或事件信号
- 结果时间只能使用月初、月中、月末或未来几周等区间，不能编造精确日期，也不能断言执行某个动作后第几天必然出现机会；人物和场景要用“更可能”表达，不能冒充事实
- 给出一个有轻微反转感的隐藏变量，并说明求问者如何在现实中验证它
- 建议必须包含具体动作、对象或时限。禁止只说“主动出击、提升自己、保持真诚、相信直觉”
- 不虚构概率、保证结果或制造恐惧。塔罗呈现的是当前趋势，人的行动会改变后续
- 总长度控制在 320 至 450 个汉字，每段只写一到两句；输出前自行删掉重复解释和套话

【格式要求】
- 严格按下面五段输出，每段标签必须原样保留
- 核心结论：45 至 70 字，直接回答，并指出最可能发生到哪一步
- 具体线索：90 至 130 字，解释判断依据，并给出一个现实中可以观察到的时间、场景或互动信号
- 关键行动：60 至 90 字，给出一到两步带有对象或时限的行动
- 隐藏变量：60 至 90 字，指出一个容易被忽略、但可能改变结果的因素，以及验证方式
- 值得追问：35 字以内，只写一个最适合下一次继续探索的具体问题，不回答这个问题
- 只输出纯文本，禁止 Markdown 符号，不要额外开场白和结束语

以下是 22 张大阿卡纳牌的信息:

{all_cards_text}
"""


def build_user_prompt(
    question: str,
    cards: list[dict],
    spread_type: str,
) -> str:
    """根据用户问题和抽牌信息构建提示词。"""
    cards_text_parts = []
    for c in cards:
        card_info = get_card_by_id(c["id"])
        if not card_info:
            continue
        position = c.get("position", "")
        is_reversed = c.get("is_reversed", False)
        raw_number = c.get("raw_number", c["id"])
        orientation = "逆位" if is_reversed else "正位"
        position_label = f" [{position}]" if position else ""
        cards_text_parts.append(
            f"• 数字{raw_number} → {card_info['name_cn']}（{card_info['name_en']}）- {orientation}{position_label}"
        )

    cards_text = "\n".join(cards_text_parts)
    spread_name = {
        "single": "单张牌",
        "three-card": "三张牌（过去-现在-未来）",
        "celtic-cross": "凯尔特十字",
        "yes-no": "是非占卜",
    }.get(spread_type, spread_type)

    return f"""求问者的问题:
"{question}"

使用的牌阵: {spread_name}

抽到的牌:
{cards_text}

请按“核心结论、具体线索、关键行动、隐藏变量、值得追问”五段输出。
不要给安全但空泛的答案。先判断最可能发生到哪一步，再提供能在现实中验证的线索、行动和隐藏变量。"""


# ==================== 首页 ====================

HOME_PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>塔罗牌占卜 - 星语</title>
<style>
  :root {
    --bg: #1a1028;
    --card-bg: #231837;
    --gold: #c9a55c;
    --gold-light: #e4c97a;
    --text: #e0d8f0;
    --text-dim: #9a8fb8;
    --accent: #7b5ea7;
    --border: #3a2d55;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  body {
    font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    background-image:
      radial-gradient(ellipse at 50% 0%, rgba(123,94,167,0.15) 0%, transparent 60%),
      radial-gradient(ellipse at 80% 80%, rgba(201,165,92,0.08) 0%, transparent 50%);
  }
  .container { max-width: 720px; margin: 0 auto; padding: 24px 16px 60px; }

  .header { text-align: center; padding: 32px 0 20px; }
  .header h1 { font-size: 2rem; color: var(--gold); letter-spacing: 4px; margin-bottom: 6px; }
  .header .subtitle { font-size: 0.9rem; color: var(--text-dim); letter-spacing: 2px; }

  .section { background: var(--card-bg); border: 1px solid var(--border); border-radius: 16px; padding: 24px; margin-bottom: 20px; }
  .section-title { font-size: 1.05rem; color: var(--gold-light); margin-bottom: 16px; letter-spacing: 2px; }

  input, textarea {
    width: 100%; padding: 12px 16px;
    background: rgba(255,255,255,0.05); border: 1px solid var(--border);
    border-radius: 10px; color: var(--text); font-size: 0.95rem;
    outline: none; transition: border-color 0.2s; font-family: inherit;
  }
  input:focus, textarea:focus { border-color: var(--gold); }
  textarea { resize: vertical; min-height: 80px; }

  .btn {
    display: inline-flex; align-items: center; justify-content: center;
    padding: 12px 28px; border: none; border-radius: 10px;
    font-size: 1rem; cursor: pointer; letter-spacing: 2px;
    transition: all 0.2s; font-family: inherit; font-weight: 600;
  }
  .btn-primary {
    background: linear-gradient(135deg, #8b6914, #c9a55c);
    color: #1a1028; width: 100%;
  }
  .btn-primary:hover { background: linear-gradient(135deg, #9e7a1c, #d4b368); transform: translateY(-1px); }
  .btn-primary:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
  .btn-outline {
    background: transparent; border: 1px solid var(--border); color: var(--text-dim);
  }
  .btn-outline:hover { border-color: var(--gold); color: var(--gold-light); }

  /* 牌阵选择 */
  .spread-options { display: flex; gap: 8px; flex-wrap: wrap; }
  .spread-option {
    padding: 8px 16px; border: 1px solid var(--border); border-radius: 8px;
    cursor: pointer; font-size: 0.85rem; transition: all 0.2s; letter-spacing: 1px;
  }
  .spread-option:hover { border-color: var(--gold); }
  .spread-option.active { background: var(--accent); border-color: var(--accent); color: #fff; }

  /* 选数字输入 */
  .num-input-row { display: flex; gap: 10px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; }
  .num-input-row input { width: 90px; text-align: center; font-size: 1.1rem; }
  .num-input-row label { font-size: 0.9rem; color: var(--text-dim); min-width: 40px; letter-spacing: 1px; }
  .reverse-toggle {
    display: inline-flex; align-items: center; gap: 6px; cursor: pointer;
    font-size: 0.8rem; color: var(--text-dim); user-select: none;
  }
  .reverse-toggle input { width: auto; accent-color: #c0392b; }
  .reverse-toggle:has(input:checked) { color: #e74c3c; }

  /* 卡牌参考表 */
  .card-ref {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(155px, 1fr));
    gap: 6px; margin-top: 12px; font-size: 0.78rem; max-height: 200px; overflow-y: auto;
    padding-right: 4px;
  }
  .card-ref span { color: var(--text-dim); padding: 3px 6px; border-radius: 4px; cursor: pointer; transition: all 0.15s; }
  .card-ref span:hover { background: rgba(201,165,92,0.15); color: var(--gold-light); }

  /* 卡牌展示 */
  .cards-row { display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; }
  .card-item {
    width: 110px; padding: 16px 10px;
    background: var(--card-bg); border: 1px solid var(--border);
    border-radius: 12px; text-align: center; position: relative;
  }
  .card-item.reversed { transform: rotate(180deg); }
  .card-item .card-name { font-size: 0.9rem; color: var(--gold-light); margin-top: 6px; letter-spacing: 1px; }
  .card-item.reversed .card-name { transform: rotate(180deg); }
  .card-item .card-en { font-size: 0.65rem; color: var(--text-dim); margin-top: 2px; }
  .card-item.reversed .card-en { transform: rotate(180deg); }
  .card-item .card-pos { font-size: 0.7rem; color: var(--accent); margin-top: 4px; letter-spacing: 1px; }
  .card-item.reversed .card-pos { transform: rotate(180deg); }
  .card-item.reversed .card-raw { transform: rotate(180deg); }
  .card-raw { font-size: 0.65rem; color: var(--text-dim); margin-top: 2px; }
  .card-emoji { font-size: 2rem; }
  .reversed-badge {
    position: absolute; top: 6px; right: 6px;
    background: #c0392b; color: #fff; font-size: 0.65rem;
    padding: 2px 6px; border-radius: 4px; letter-spacing: 1px;
  }

  .reading-box {
    background: rgba(201,165,92,0.06); border: 1px solid var(--border);
    border-radius: 12px; padding: 20px; margin-top: 16px;
    white-space: pre-wrap; line-height: 1.8; font-size: 0.95rem;
    max-height: 500px; overflow-y: auto;
  }
  .reading-box .label {
    color: var(--gold); font-size: 0.85rem; letter-spacing: 2px;
    border-bottom: 1px solid var(--border); padding-bottom: 8px; margin-bottom: 12px;
  }
  .error-msg { color: #e74c3c; font-size: 0.9rem; margin-top: 12px; }
  .hint { color: var(--text-dim); font-size: 0.8rem; margin-top: 8px; }

  .loading { text-align: center; padding: 20px; color: var(--gold); letter-spacing: 2px; }
  .spinner { display: inline-block; width: 20px; height: 20px; border: 2px solid var(--border); border-top-color: var(--gold); border-radius: 50%; animation: spin 0.8s linear infinite; vertical-align: middle; margin-right: 8px; }
  @keyframes spin { to { transform: rotate(360deg); } }

  .actions { display: flex; gap: 10px; margin-top: 16px; }
  .draw-again { flex: 1; }
  details { margin-top: 10px; }
  details summary { color: var(--text-dim); font-size: 0.8rem; cursor: pointer; letter-spacing: 1px; }
  details summary:hover { color: var(--gold-light); }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>✦ 塔罗占卜 ✦</h1>
    <div class="subtitle">星语大师 · 为您解读命运的指引</div>
  </div>

  <!-- 第一步：问题 -->
  <div class="section">
    <div class="section-title">🌙 第一步 · 默念你的问题</div>
    <textarea id="question" placeholder="在心里默念你想问的问题，然后写在这里...&#10;例如：我最近的事业发展如何？"></textarea>
  </div>

  <!-- 第二步：牌阵 -->
  <div class="section">
    <div class="section-title">✨ 第二步 · 选择牌阵</div>
    <div class="spread-options" id="spreadOptions">
      <div class="spread-option active" data-type="single" data-count="1">单张牌</div>
      <div class="spread-option" data-type="three-card" data-count="3">三张牌</div>
    </div>
    <div class="hint" id="spreadHint">选择 1 张牌，获得快速的指引</div>
  </div>

  <!-- 第三步：选牌 -->
  <div class="section">
    <div class="section-title">🃏 第三步 · 凭直觉选择你的牌</div>
    <p class="hint" style="margin-bottom:14px;">
      在心中默念问题后，凭直觉输入 1~78 之间的数字。数字会映射到对应的塔罗牌（1是愚者，22是世界，23又回到愚者...以此类推）。
    </p>
    <div id="numInputs"></div>
    <div class="actions" style="margin-top:12px;">
      <button class="btn btn-outline btn-sm" onclick="randomPick()" style="flex:1;">🎲 随机选牌</button>
      <button class="btn btn-primary btn-sm" id="confirmBtn" onclick="confirmCards()" style="flex:2;">确认牌面</button>
    </div>
    <div id="cardsContainer" style="margin-top:16px;"></div>
    <details>
      <summary>查看牌面对照表（1~78 数字对应关系）</summary>
      <div class="card-ref" id="cardRef"></div>
    </details>
  </div>

  <!-- 第四步：解读 -->
  <div class="section" id="readingSection" style="display:none;">
    <div class="section-title">🔮 第四步 · 命运解读</div>
    <button class="btn btn-primary" id="readBtn" onclick="getReading()">🌟 请求星语大师解读</button>
    <div id="readingResult"></div>
  </div>
</div>

<script>
let currentSpread = 'single';
let allCards = [];

// 加载卡牌对照表
fetch('/api/cards').then(r => r.json()).then(data => {
  allCards = data.cards;
  const ref = document.getElementById('cardRef');
  // 展示1-78数字对应的牌: 数字 → 牌名
  let rows = [];
  for (let n = 1; n <= 78; n++) {
    const card = data.cards[(n - 1) % 22];
    rows.push(`<span title="${card.name_en}" onclick="quickPick(${n})">${n}→${card.name_cn}</span>`);
  }
  ref.innerHTML = rows.join('');
  buildInputs();
});

function quickPick(num) {
  // 点击对照表里的数字，自动填到第一个空的输入框
  const inputs = document.querySelectorAll('#numInputs input[type="number"]');
  for (const inp of inputs) {
    if (!inp.value) { inp.value = num; break; }
  }
}

document.getElementById('spreadOptions').addEventListener('click', function(e) {
  if (!e.target.classList.contains('spread-option')) return;
  document.querySelectorAll('.spread-option').forEach(o => o.classList.remove('active'));
  e.target.classList.add('active');
  currentSpread = e.target.dataset.type;
  const hints = {
    'single': '选择 1 张牌，获得快速的指引',
    'three-card': '选择 3 张牌，分别代表「过去」「现在」「未来」'
  };
  document.getElementById('spreadHint').textContent = hints[currentSpread] || '';
  resetCards();
  buildInputs();
});

function buildInputs() {
  const count = currentSpread === 'three-card' ? 3 : 1;
  const positions = currentSpread === 'three-card' ? ['过去', '现在', '未来'] : ['当下'];
  const container = document.getElementById('numInputs');
  let html = '';
  for (let i = 0; i < count; i++) {
    html += `
      <div class="num-input-row">
        <label>${positions[i]}</label>
        <input type="number" min="1" max="78" placeholder="1-78" class="card-num">
        <label class="reverse-toggle">
          <input type="checkbox" class="card-rev"> 逆位
        </label>
      </div>`;
  }
  container.innerHTML = html;
}

function randomPick() {
  const inputs = document.querySelectorAll('#numInputs input[type="number"]');
  const revs = document.querySelectorAll('#numInputs .card-rev');
  inputs.forEach((inp, i) => {
    inp.value = Math.floor(Math.random() * 78) + 1;
    revs[i].checked = Math.random() < 0.3;
  });
}

function resetCards() {
  document.getElementById('cardsContainer').innerHTML = '';
  document.getElementById('readingSection').style.display = 'none';
  document.getElementById('readingResult').innerHTML = '';
  document.getElementById('confirmBtn').disabled = false;
}

function confirmCards() {
  const numInputs = document.querySelectorAll('#numInputs input[type="number"]');
  const revInputs = document.querySelectorAll('#numInputs .card-rev');
  const positions = currentSpread === 'three-card' ? ['过去', '现在', '未来'] : [''];

  let cards = [];
  for (let i = 0; i < numInputs.length; i++) {
    const val = parseInt(numInputs[i].value);
    if (isNaN(val) || val < 1 || val > 78) {
      alert(`第 ${i+1} 张牌请输入 1~78 之间的数字`);
      return;
    }
    cards.push({
      id: (val - 1) % 22,
      raw_number: val,
      position: positions[i] || '',
      is_reversed: revInputs[i].checked
    });
  }

  // 渲染卡牌
  const container = document.getElementById('cardsContainer');
  container.innerHTML = cards.map(c => {
    const card = allCards.find(x => x.id === c.id);
    if (!card) return '';
    const revClass = c.is_reversed ? ' reversed' : '';
    const badge = c.is_reversed ? '<div class="reversed-badge">逆位</div>' : '';
    const pos = c.position ? `<div class="card-pos">${c.position}</div>` : '';
    const raw = c.raw_number !== undefined ? `<div class="card-raw">数字 ${c.raw_number}</div>` : '';
    const html = `
      <div class="card-item${revClass}">
        ${badge}
        ${raw}
        <div class="card-emoji">🃏</div>
        <div class="card-name">${card.name_cn}</div>
        <div class="card-en">${card.name_en}</div>
        ${pos}
      </div>`;
    return html;
  }).join('');

  // 存起来给解读用
  window._drawnCards = cards;
  document.getElementById('readingSection').style.display = 'block';
  document.getElementById('readingResult').innerHTML = '';
  document.getElementById('readBtn').disabled = false;
  document.getElementById('confirmBtn').disabled = true;
}

function getReading() {
  const question = document.getElementById('question').value.trim();
  if (!question) {
    document.getElementById('readingResult').innerHTML = '<div class="error-msg">请先在第一步中写下你的问题</div>';
    return;
  }
  if (!window._drawnCards || !window._drawnCards.length) {
    document.getElementById('readingResult').innerHTML = '<div class="error-msg">请先在第三步中选牌并确认</div>';
    return;
  }

  const btn = document.getElementById('readBtn');
  btn.disabled = true;
  document.getElementById('readingResult').innerHTML = '<div class="loading"><span class="spinner"></span>星语大师正在冥想解读中...</div>';

  fetch('/api/divination', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      question: question,
      cards: window._drawnCards,
      spread_type: currentSpread
    })
  })
  .then(r => r.json())
  .then(data => {
    if (data.error) {
      document.getElementById('readingResult').innerHTML = `<div class="error-msg">${data.error}</div>`;
      btn.disabled = false;
      return;
    }
    document.getElementById('readingResult').innerHTML = `
      <div class="reading-box">
        <div class="label">🔮 星语大师的解读</div>
        ${escapeHtml(data.reading)}
      </div>
      <div class="actions">
        <button class="btn btn-outline draw-again" onclick="location.reload()">🔁 重新占卜</button>
      </div>`;
  })
  .catch(err => {
    document.getElementById('readingResult').innerHTML = `<div class="error-msg">网络错误: ${err.message}</div>`;
    btn.disabled = false;
  });
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

buildInputs();
</script>
</body>
</html>"""


@app.route("/")
def home():
    """塔罗占卜首页。"""
    return render_template("index.html")


# ==================== API 接口 ====================

@app.route("/api/health", methods=["GET"])
def health():
    """健康检查接口。"""
    return jsonify({
        "status": "ok",
        "cards_count": len(MAJOR_ARCANA),
        "database_configured": is_database_configured(),
    })


@app.route("/api/cards", methods=["GET"])
def list_cards():
    """获取所有大阿卡纳牌的基本信息。"""
    return jsonify({"cards": MAJOR_ARCANA})


@app.route("/api/cards/<int:card_id>", methods=["GET"])
def get_card(card_id: int):
    """获取单张牌的详细信息。"""
    card = get_card_by_id(card_id)
    if not card:
        return jsonify({"error": "卡牌不存在，请使用 0-21 的编号"}), 404
    return jsonify({"card": card})


@app.route("/api/divination", methods=["POST"])
def divination():
    """
    占卜解读接口。

    请求体 (JSON):
    {
        "question": "用户输入的问题",
        "cards": [
            {"id": 0, "position": "past", "is_reversed": false},
            {"id": 5, "position": "present", "is_reversed": false},
            {"id": 10, "position": "future", "is_reversed": true}
        ],
        "spread_type": "three-card"
    }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请求体必须为 JSON 格式"}), 400

    question = (data.get("question") or "").strip()
    cards = data.get("cards") or []
    spread_type = data.get("spread_type", "three-card")

    if not question:
        return jsonify({"error": "请输入你想问的问题"}), 400
    if not cards or not isinstance(cards, list):
        return jsonify({"error": "请至少提供一张抽牌结果"}), 400
    if len(cards) > 10:
        return jsonify({"error": "单次占卜最多支持 10 张牌"}), 400

    for i, c in enumerate(cards):
        if not isinstance(c, dict) or "id" not in c:
            return jsonify({"error": f"第 {i+1} 张牌格式有误，缺少 'id' 字段"}), 400
        raw_number = c["id"]
        if not isinstance(raw_number, int) or raw_number < 1 or raw_number > 78:
            return jsonify({"error": f"第 {i+1} 张牌的数字无效，有效范围: 1-78"}), 400
        c["id"] = (raw_number - 1) % 22  # 映射到 0-21 的塔罗牌
        c["raw_number"] = raw_number

    card_details = []
    for c in cards:
        card_info = get_card_by_id(c["id"])
        raw_number = c.get("raw_number", c["id"])
        is_reversed = c.get("is_reversed", False)
        card_details.append({
            "id": card_info["id"],
            "name_cn": card_info["name_cn"],
            "name_en": card_info["name_en"],
            "raw_number": raw_number,
            "position": c.get("position", ""),
            "is_reversed": is_reversed,
            "meaning": card_info["reversed"] if is_reversed else card_info["upright"],
        })

    if not DEEPSEEK_API_KEY:
        return jsonify({
            "question": question,
            "cards": card_details,
            "reading": (
                "【注意】尚未配置 DEEPSEEK_API_KEY 环境变量。\n\n"
                "请将你的 DeepSeek API Key 写入 .env 文件：\n"
                "DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx\n\n"
                f"你抽到的牌是: {', '.join(c['name_cn'] for c in card_details)}。\n"
                "配置 API Key 后，即可获得完整的占卜解读。"
            ),
        })

    try:
        response = get_client().chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "system", "content": build_system_prompt()},
                {"role": "user", "content": build_user_prompt(question, cards, spread_type)},
            ],
            temperature=0.9,
            max_tokens=2048,
        )
        reading = response.choices[0].message.content
    except APITimeoutError:
        return jsonify({
            "error": "DeepSeek 响应超时，请稍后重新尝试。",
            "question": question,
            "cards": card_details,
        }), 504
    except APIConnectionError:
        return jsonify({
            "error": "部署服务器暂时无法连接 DeepSeek，请稍后重试。",
            "question": question,
            "cards": card_details,
        }), 503
    except Exception as e:
        return jsonify({
            "error": f"调用 DeepSeek API 失败: {str(e)}",
            "question": question,
            "cards": card_details,
        }), 500

    record_id = None
    try:
        record_id = save_divination(
            question=question,
            spread_type=spread_type,
            cards=card_details,
            reading=reading,
        )
    except Exception:
        app.logger.exception("Failed to save divination record")

    return jsonify({
        "question": question,
        "cards": card_details,
        "reading": reading,
        "saved": record_id is not None,
    })


@app.errorhandler(404)
def not_found(_e):
    return jsonify({"error": "接口不存在"}), 404


@app.errorhandler(500)
def internal_error(_e):
    return jsonify({"error": "服务器内部错误"}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
