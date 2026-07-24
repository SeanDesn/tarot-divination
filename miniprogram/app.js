App({
  onLaunch() {
    // "本次记录"只跨页面保留，不跨小程序冷启动保留。
    wx.removeStorageSync("tarotVisitHistory");
  },
  globalData: {
    apiBaseUrl: "https://tarot.seandesn.top"
  }
});
