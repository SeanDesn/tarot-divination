const { request } = require("../../utils/request");
const { parseReading } = require("../../utils/reading");

const HISTORY_KEY = "tarotVisitHistory";
const READING_LABELS = [
  "核心结论",
  "具体线索",
  "关键行动",
  "隐藏变量",
  "值得追问"
];

Page({
  data: {
    question: "",
    spreadType: "single",
    spreadHint: "适合明确的问题，快速看清当前最重要的信息。",
    tone: "balanced",
    cardInputs: [],
    revealedCards: [],
    allCards: [],
    loading: false,
    error: "",
    reading: "",
    readingSections: [],
    saved: false,
    history: []
  },

  onLoad() {
    this.buildInputs("single");
    this.loadCards();
    this.loadHistory();
  },

  onShow() {
    this.loadHistory();
  },

  async loadCards() {
    try {
      const data = await request("/api/cards");
      this.setData({ allCards: data.cards || [] });
    } catch (error) {
      this.setData({ error: `牌面加载失败：${error.message}` });
    }
  },

  loadHistory() {
    const stored = wx.getStorageSync(HISTORY_KEY);
    this.setData({ history: Array.isArray(stored) ? stored : [] });
  },

  buildInputs(spreadType) {
    const positions = spreadType === "single"
      ? ["当下"]
      : ["过去", "现在", "未来"];
    this.setData({
      cardInputs: positions.map((position) => ({
        position,
        number: "",
        reversed: false
      })),
      revealedCards: [],
      reading: "",
      readingSections: [],
      error: ""
    });
  },

  onQuestionInput(event) {
    this.setData({ question: event.detail.value });
  },

  selectSpread(event) {
    const spreadType = event.currentTarget.dataset.type;
    this.setData({
      spreadType,
      spreadHint: spreadType === "single"
        ? "适合明确的问题，快速看清当前最重要的信息。"
        : "过去、现在与未来三张牌，用来观察一件事的发展脉络。"
    });
    this.buildInputs(spreadType);
  },

  selectTone(event) {
    this.setData({ tone: event.currentTarget.dataset.tone });
  },

  onNumberInput(event) {
    const index = event.currentTarget.dataset.index;
    this.setData({
      [`cardInputs[${index}].number`]: event.detail.value
    });
  },

  onReverseChange(event) {
    const index = event.currentTarget.dataset.index;
    this.setData({
      [`cardInputs[${index}].reversed`]: event.detail.value
    });
  },

  randomPick() {
    const cardInputs = this.data.cardInputs.map((item) => ({
      ...item,
      number: String(Math.floor(Math.random() * 78) + 1),
      reversed: Math.random() < 0.3
    }));
    this.setData({ cardInputs, revealedCards: [], error: "" });
  },

  revealCards() {
    if (!this.data.allCards.length) {
      this.setData({ error: "牌面尚未加载完成，请稍后再试。" });
      return;
    }

    const invalid = this.data.cardInputs.some((item) => {
      const number = Number(item.number);
      return !Number.isInteger(number) || number < 1 || number > 78;
    });
    if (invalid) {
      this.setData({ error: "每个数字都必须是 1 至 78 之间的整数。" });
      return;
    }

    const revealedCards = this.data.cardInputs.map((item) => {
      const number = Number(item.number);
      const card = this.data.allCards[(number - 1) % 22];
      return {
        rawNumber: number,
        position: item.position,
        isReversed: item.reversed,
        nameCn: card.name_cn,
        nameEn: card.name_en
      };
    });
    this.setData({ revealedCards, error: "", readingSections: [] });
  },

  async getReading() {
    const question = this.data.question.trim();
    if (!question) {
      this.setData({ error: "请先写下真正想问的问题。" });
      return;
    }
    if (!this.data.revealedCards.length) {
      this.setData({ error: "请先选择数字并揭示牌面。" });
      return;
    }

    this.setData({ loading: true, error: "", readingSections: [] });
    try {
      const cards = this.data.cardInputs.map((item) => ({
        id: Number(item.number),
        position: item.position,
        is_reversed: item.reversed
      }));
      const data = await request("/api/divination", {
        method: "POST",
        data: {
          question,
          cards,
          spread_type: this.data.spreadType,
          tone: this.data.tone
        }
      });
      const reading = data.reading || "";
      this.setData({
        loading: false,
        reading,
        readingSections: parseReading(reading, READING_LABELS),
        saved: Boolean(data.saved)
      });
      this.saveHistory({
        question,
        tone: this.data.tone,
        cards: data.cards || [],
        reading
      });
    } catch (error) {
      this.setData({ loading: false, error: error.message });
    }
  },

  saveHistory(entry) {
    const history = [
      {
        ...entry,
        cardsText: (entry.cards || []).map((card) => (
          `${card.name_cn}${card.is_reversed ? "逆位" : "正位"}`
        )).join(" · "),
        id: `${Date.now()}-${Math.random()}`,
        time: this.formatTime(new Date()),
        open: false
      },
      ...this.data.history
    ].slice(0, 12);
    wx.setStorageSync(HISTORY_KEY, history);
    this.setData({ history });
  },

  formatTime(date) {
    const pad = (value) => String(value).padStart(2, "0");
    return `${pad(date.getHours())}:${pad(date.getMinutes())}`;
  },

  toggleHistory(event) {
    const index = event.currentTarget.dataset.index;
    this.setData({
      [`history[${index}].open`]: !this.data.history[index].open
    });
  },

  clearHistory() {
    wx.removeStorageSync(HISTORY_KEY);
    this.setData({ history: [] });
  },

  copyReading() {
    if (!this.data.reading) return;
    wx.setClipboardData({ data: this.data.reading });
  },

  exploreFollowUp(event) {
    const question = event.currentTarget.dataset.question;
    this.setData({
      question,
      reading: "",
      readingSections: [],
      revealedCards: []
    });
    this.buildInputs(this.data.spreadType);
    wx.pageScrollTo({ scrollTop: 0, duration: 250 });
  },

  resetReading() {
    this.setData({
      question: "",
      reading: "",
      readingSections: [],
      revealedCards: [],
      error: ""
    });
    this.buildInputs(this.data.spreadType);
    wx.pageScrollTo({ scrollTop: 0, duration: 250 });
  }
});
