const app = getApp();

function request(path, options) {
  const config = options || {};
  return new Promise((resolve, reject) => {
    wx.request({
      url: `${app.globalData.apiBaseUrl}${path}`,
      method: config.method || "GET",
      data: config.data || {},
      timeout: 90000,
      header: {
        "content-type": "application/json"
      },
      success(response) {
        const body = response.data || {};
        if (response.statusCode >= 200 && response.statusCode < 300 && !body.error) {
          resolve(body);
          return;
        }
        reject(new Error(body.error || `请求失败（${response.statusCode}）`));
      },
      fail(error) {
        const message = error && error.errMsg
          ? error.errMsg.replace("request:fail", "").trim()
          : "网络连接失败";
        reject(new Error(message || "网络连接失败"));
      }
    });
  });
}

module.exports = {
  request
};
