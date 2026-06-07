# 🏮 独家御膳房 — 网页版

专属微信小程序菜单的**免费网页版**，无需注册小程序，无需服务器，两人随时随地都能用。

## ✨ 特点

- 🆓 **完全免费** — 使用 Supabase 免费云数据库
- 📱 **手机+电脑** — 响应式设计，浏览器打开即用
- 🔗 **两人共享** — 女友下单，你实时看到订单
- 🎨 **精美 UI** — 宫墙红+鎏金配色，古风御膳房
- ⚡ **零部署** — 一个 HTML 文件，拖到浏览器就能用

## 🚀 3 步开始使用（约 5 分钟）

### 第 1 步：注册 Supabase（免费云数据库）

1. 打开 [supabase.com](https://supabase.com)
2. 点击 **Start your project**（用 GitHub 账号登录最快）
3. 创建新项目：
   - Name: `yushanfang`
   - Database Password: 设置一个密码（记下来）
   - Region: 选择 **Northeast Asia (Tokyo)** 最快
4. 等待数据库创建完成（约 1 分钟）

### 第 2 步：创建数据库表

1. 在 Supabase 控制台左侧点击 **SQL Editor**
2. 点击 **New query**
3. 复制 `setup.sql` 文件的全部内容，粘贴进去
4. 点击右下角 **Run** 执行
5. 左侧 **Table Editor** 应该能看到 `menu_items` 和 `orders` 两个表，并且有 17 道菜品数据

### 第 3 步：配置网页

1. 在 Supabase 控制台左侧点击 **Project Settings** → **API**
2. 复制 **Project URL**（例如 `https://xxxxx.supabase.co`）
3. 复制 **anon public key**（以 `eyJ...` 开头的一长串）
4. 用文本编辑器（记事本）打开 `index.html`
5. 找到第 19 行附近，替换：
   ```javascript
   const SUPABASE_URL = 'YOUR_SUPABASE_URL';      // 改成你的 Project URL
   const SUPABASE_KEY = 'YOUR_SUPABASE_ANON_KEY'; // 改成你的 anon key
   ```
6. 保存文件

### 🎉 完成！

直接把 `index.html` 文件：
- **手机打开**：发到微信 → 用浏览器打开
- **电脑打开**：双击文件
- **推荐**：部署到 Vercel（免费，见下方），生成一个链接分享给女友

---

## 📱 使用说明

| 角色 | 操作 |
|------|------|
| **女友** | 打开网页 → 输入名字 → 逛菜单 → 加入购物车 → 提交订单 |
| **你** | 打开网页 → 切换到「订单」→「收到的单」→ 接单 → 烹饪 → 完成 |

- 订单每 5 秒自动刷新
- 在菜单页输入名字可以区分不同人的订单
- 购物车数据存在手机本地

---

## 🌐 部署到 Vercel（免费，推荐）

部署后你会得到一个 `https://xxx.vercel.app` 链接，发给女友就能用。

1. 注册 [vercel.com](https://vercel.com)（用 GitHub 登录）
2. 把 `index.html` 放到 GitHub 仓库中
3. 在 Vercel 中导入该仓库
4. 一键部署，获得链接

> 或者更简单：把 `index.html` 上传到任何静态托管服务（GitHub Pages、Netlify 等）

---

## 📁 项目文件

```
yushanfang-web/
├── index.html        # 主文件（前端 SPA）
├── setup.sql         # 数据库初始化 SQL
├── server.py         # （可选）本地服务器方案
└── README.md         # 本文件
```

## 🔒 安全说明

- Supabase anon key 是**公开的**，仅用于浏览器端访问
- RLS（行级别安全）已开启，任何人都可以读写订单（适合两人使用场景）
- 如需更严格的权限，可修改 Supabase 中的 RLS 策略

## ❓ 常见问题

**Q: 免费版有什么限制？**
A: Supabase 免费版提供 500MB 数据库 + 每月 50,000 次 API 请求，两人使用完全足够。

**Q: 可以加自己的菜品吗？**
A: 可以！在 Supabase → Table Editor → menu_items 中添加或修改记录。

**Q: 怎么添加菜品图片？**
A: 在 Supabase → Storage 中上传图片，复制图片 URL，更新 menu_items 中的 emoji 字段（或者新增 image_url 字段）。
