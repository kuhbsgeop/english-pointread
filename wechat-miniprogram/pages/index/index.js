Page({
  data: {
    // 微信小程序业务域名必须在 mp.weixin.qq.com 后台单独验证。
    url: 'https://www.liangziheikeji.com/english-pointread/?v=20261212-topic-palace-step-151'
  },
  // 点读/记忆宫殿学习时保持屏幕常亮：web-view 页面显示期间常亮，离开恢复系统设置。
  onShow() {
    wx.setKeepScreenOn({ keepScreenOn: true, fail() {} });
  },
  onHide() {
    wx.setKeepScreenOn({ keepScreenOn: false, fail() {} });
  },
  onUnload() {
    wx.setKeepScreenOn({ keepScreenOn: false, fail() {} });
  },
  onShareAppMessage() {
    return { title: '英说点读', path: '/pages/home/index' };
  }
});
