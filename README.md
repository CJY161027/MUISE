# 音频控制器 - 网站代码

本目录是音频控制器官方网站的可部署打包单元，包含网站页面与安装向导源代码，以及一键打包命令。

## 目录结构

```
website/
├── index.html                  # 网站页面（下载按钮指向 dist/audio-controller-setup.exe）
├── installer.py                # 安装向导源代码（已拷入网站代码）
├── app_icon.ico                # 安装向导图标
├── codes.json                  # 邀请码数据（打包进安装向导）
├── 音频控制器安装向导.spec      # PyInstaller 打包配置（datas 引用 ../dist/）
├── build.bat                   # 打包命令入口（双击运行）
├── build.ps1                   # 打包脚本主逻辑（build.bat 调用）
├── netlify.toml                # Netlify 部署配置（headers + redirects）
├── _headers                    # Netlify 大文件下载 HTTP 头（兜底）
├── _redirects                  # Netlify SPA 回退
├── README.md                   # 本说明
└── dist/                       # 打包输出目录（构建后生成）
    └── audio-controller-setup.exe   # 英文文件名，避免中文 URL 编码问题
```

## 打包命令

在 `website/` 目录下，双击 `build.bat` 或在终端执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1
```

脚本会自动完成以下步骤：

1. 检查主项目 `../dist/音频控制器.exe`，若缺失则自动构建
2. 检查主项目 `../dist/卸载向导.exe`，若缺失则自动构建
3. 清理 `website/build` 与 `website/dist` 旧产物
4. 使用 `音频控制器安装向导.spec` 调用 PyInstaller 构建安装向导
5. 将输出文件重命名为英文文件名 `audio-controller-setup.exe`（避免 Netlify 中文 URL 编码下载失败）

## 部署到 Netlify（推荐）

### 方式一：拖拽部署（最简单）

1. 打开 https://app.netlify.com/drop
2. 将整个 `website/` 文件夹拖拽到页面
3. 等待部署完成，获得访问链接

### 方式二：构建目录部署

1. 在 Netlify 创建新站点
2. Build command：留空（纯静态站点）
3. Publish directory：`website`
4. 将 `website/` 目录作为部署根目录上传

### 为什么用英文文件名？

早期版本直接使用中文文件名 `音频控制器安装向导.exe`，在 Netlify 上下载时浏览器会报"无法从网站上提取文件"。原因是中文文件名在 URL 编码、CDN 缓存、浏览器下载处理链上容易出问题。改为英文文件名 `audio-controller-setup.exe` 后可稳定下载，用户下载保存时仍会看到中文文件名（由 `<a download>` 属性控制）。

### 下载时的用户体验

- 网站上显示的是"音频控制器安装向导"
- 下载时浏览器保存的文件名是 `音频控制器安装向导.exe`（由 `link.download` 指定）
- 这一切对用户透明

## 其他部署方式

### GitHub Pages / Cloudflare Pages

1. 将 `website/` 目录作为仓库根目录
2. Pages 构建：发布目录 = 根目录
3. 需要自行添加 MIME 类型配置（.exe → application/octet-stream）

### 对象存储（阿里云 OSS / 腾讯云 COS / AWS S3）

1. 上传 `website/` 全部文件
2. 在 Bucket 中为 `.exe` 设置 MIME 类型为 `application/octet-stream`
3. 绑定 CDN 加速

## 版本同步

`index.html` 与 `installer.py` 中的版本号需保持一致。每次发版修改时，同步更新：

- `installer.py` 中的 `VERSION = "x.x.x"`
- `index.html` 中三处版本号（hero 区、SVG、下载卡片）以及更新日期

## 依赖

- Python 3.10+（开发环境为 3.12）
- PyInstaller 6.x（`pip install pyinstaller`）
- 主项目根目录的 `音频控制器.spec` 与 `卸载向导.spec` 可正常构建
