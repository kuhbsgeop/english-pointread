Page({
  data: {
    // 微信小程序业务域名必须在 mp.weixin.qq.com 后台单独验证。
    url: 'https://www.liangziheikeji.com/english-pointread/?v=20261025-pattern-directory-122'
  },
  onShareAppMessage() {
    return { title: '英说点读', path: '/pages/home/index' };
  }
});
