Page({
  data: {
    // 微信小程序业务域名必须在 mp.weixin.qq.com 后台单独验证。
    url: 'https://www.liangziheikeji.com/english-pointread/?v=20261022-directory-pager-1'
  },
  onShareAppMessage() {
    return { title: '英语沟通过雅思', path: '/pages/home/index' };
  }
});
