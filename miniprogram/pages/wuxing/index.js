const { request } = require("../../utils/request");
const { parseReading } = require("../../utils/reading");

const READING_LABELS = [
  "年度主调",
  "五行线索",
  "机会信号",
  "现实阻力",
  "行动锦囊",
  "需要留意"
];

const ASPECTS = [
  { key: "comprehensive", mark: "全", label: "综合运势" },
  { key: "wealth", mark: "财", label: "财运" },
  { key: "career", mark: "业", label: "事业" },
  { key: "study", mark: "学", label: "学业" },
  { key: "love", mark: "缘", label: "感情" },
  { key: "family", mark: "家", label: "家庭" },
  { key: "health", mark: "身", label: "身心状态" },
  { key: "relationships", mark: "人", label: "人际关系" }
];

const ELEMENT_COLORS = {
  木: "#6d9b78",
  火: "#bd5b48",
  土: "#b08b52",
  金: "#c1c3bd",
  水: "#66869a"
};

Page({
  data: {
    currentYear: new Date().getFullYear(),
    targetYear: new Date().getFullYear(),
    years: [],
    months: [],
    days: [],
    birthYear: "",
    birthMonth: "",
    birthDay: "",
    birthTime: "12:00",
    timeUnknown: false,
    gender: "unspecified",
    birthplace: "",
    aspects: ASPECTS,
    aspect: "comprehensive",
    tone: "balanced",
    loading: false,
    error: "",
    chart: null,
    elementRows: [],
    reading: "",
    readingSections: [],
    saved: false
  },

  onLoad() {
    const today = new Date();
    const years = [];
    for (let year = today.getFullYear(); year >= 1900; year -= 1) {
      years.push(year);
    }
    this.setData({
      years,
      months: Array.from({ length: 12 }, (_, index) => index + 1)
    });
  },

  onYearChange(event) {
    const birthYear = this.data.years[Number(event.detail.value)];
    const today = new Date();
    const monthCount = birthYear === today.getFullYear()
      ? today.getMonth() + 1
      : 12;
    this.setData({
      birthYear,
      birthMonth: "",
      birthDay: "",
      months: Array.from({ length: monthCount }, (_, index) => index + 1),
      days: []
    });
  },

  onMonthChange(event) {
    const birthMonth = this.data.months[Number(event.detail.value)];
    const today = new Date();
    const calendarDays = new Date(this.data.birthYear, birthMonth, 0).getDate();
    const dayCount = this.data.birthYear === today.getFullYear()
      && birthMonth === today.getMonth() + 1
      ? Math.min(calendarDays, today.getDate())
      : calendarDays;
    this.setData({
      birthMonth,
      birthDay: "",
      days: Array.from({ length: dayCount }, (_, index) => index + 1)
    });
  },

  onDayChange(event) {
    this.setData({
      birthDay: this.data.days[Number(event.detail.value)]
    });
  },

  onTimeChange(event) {
    this.setData({ birthTime: event.detail.value });
  },

  onTimeUnknownChange(event) {
    this.setData({ timeUnknown: event.detail.value });
  },

  selectGender(event) {
    this.setData({ gender: event.currentTarget.dataset.gender });
  },

  onBirthplaceInput(event) {
    this.setData({ birthplace: event.detail.value });
  },

  selectTargetYear(event) {
    this.setData({ targetYear: Number(event.currentTarget.dataset.year) });
  },

  selectAspect(event) {
    this.setData({ aspect: event.currentTarget.dataset.aspect });
  },

  selectTone(event) {
    this.setData({ tone: event.currentTarget.dataset.tone });
  },

  formatBirthDate() {
    const pad = (value) => String(value).padStart(2, "0");
    return `${this.data.birthYear}-${pad(this.data.birthMonth)}-${pad(this.data.birthDay)}`;
  },

  async getFortune() {
    if (!this.data.birthYear || !this.data.birthMonth || !this.data.birthDay) {
      this.setData({ error: "请依次选择出生年份、月份和日期。" });
      return;
    }

    this.setData({
      loading: true,
      error: "",
      chart: null,
      readingSections: []
    });
    try {
      const data = await request("/api/wuxing-fortune", {
        method: "POST",
        data: {
          birth_date: this.formatBirthDate(),
          birth_time: this.data.timeUnknown ? null : this.data.birthTime,
          time_unknown: this.data.timeUnknown,
          target_year: this.data.targetYear,
          aspect: this.data.aspect,
          tone: this.data.tone,
          gender: this.data.gender,
          birthplace: this.data.birthplace.trim()
        }
      });
      const reading = data.reading || "";
      const counts = data.chart.element_counts || {};
      const total = Object.keys(counts).reduce(
        (sum, key) => sum + Number(counts[key] || 0),
        0
      );
      const elementRows = ["木", "火", "土", "金", "水"].map((element) => ({
        element,
        count: counts[element] || 0,
        width: total ? Math.round((counts[element] || 0) / total * 100) : 0,
        color: ELEMENT_COLORS[element]
      }));
      const chart = {
        ...data.chart,
        pillars: data.chart.pillars.map((item) => ({
          ...item,
          hiddenTenGodsText: (item.hidden_ten_gods || []).join(" / ")
        })),
        target_year: {
          ...data.chart.target_year,
          hiddenTenGodsText: (
            data.chart.target_year.hidden_ten_gods || []
          ).join(" / ")
        }
      };
      this.setData({
        loading: false,
        chart,
        elementRows,
        reading,
        readingSections: parseReading(reading, READING_LABELS),
        saved: Boolean(data.saved)
      });
    } catch (error) {
      this.setData({ loading: false, error: error.message });
    }
  },

  copyReading() {
    if (!this.data.reading) return;
    wx.setClipboardData({ data: this.data.reading });
  }
});
