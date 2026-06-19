# 健身计划打卡服务

基于 Web 的健身计划管理与打卡系统，支持手机浏览器访问。

## 功能

- **每周计划管理**：为周一至周日分别制定训练计划，支持对换日计划
- **训练执行**：开始训练后记录实际组数/次数/重量，支持对换或延后训练日
- **打卡墙**：月视图日历打卡、GitHub 风格年视图热力图

---

## 部署教程（宝塔面板）

### 方案一：使用 Docker（推荐，最简单）

#### 1. 安装宝塔 Docker 管理器

登录宝塔面板 → 软件商店 → 搜索 **Docker** 并安装。

#### 2. 上传项目

```bash
# 使用宝塔文件管理或 SFTP，将整个项目上传到服务器
# 例如上传到 /www/wwwroot/fitness
```

#### 3. 设置数据库密码

编辑项目中的 `docker-compose.yml`，修改以下两处为同一个密码：

```yaml
environment:
  MYSQL_ROOT_PASSWORD: 你的密码    # 第 8 行，MySQL root 密码
  DB_PASSWORD: 你的密码           # 第 34 行，Web 连接密码
```

#### 4. 启动服务

在宝塔 Docker 管理器中：
- 进入 **容器编排** → **添加编排**
- 选择项目目录（刚才上传的路径）
- 点击启动

或用 SSH 执行：

```bash
cd /www/wwwroot/fitness
docker compose up -d --build
```

#### 5. 设置反向代理（重要）

宝塔 → 网站 → 添加站点：

| 设置项     | 值                            |
|------------|-------------------------------|
| 域名       | 你的域名 或 服务器IP:端口      |
| 反向代理   | 目标 URL：`http://127.0.0.1:5000` |

完成后通过域名或 `http://IP:5000` 访问。

---

### 方案二：不使用 Docker（纯宝塔环境）

#### 1. 安装 MySQL

宝塔 → 软件商店 → 安装 **MySQL 5.7+**。

安装后创建数据库：

```sql
CREATE DATABASE fitness DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

记下数据库名、用户名和密码。

#### 2. 安装 Python 项目管理器

宝塔 → 软件商店 → 搜索并安装 **Python 项目管理器**（或类似的 Python 项目插件）。

#### 3. 上传项目

使用宝塔文件管理，将项目上传到服务器，例如 `/www/wwwroot/fitness`。

#### 4. 修改配置

编辑 `app/config.py`，将数据库连接信息改为你的 MySQL 信息（或通过环境变量传入）：

```python
# 只需确保 DB_PASSWORD 环境变量已设置即可
# 或直接修改默认值:
# DB_HOST=localhost  DB_PORT=3306  DB_USER=root
# DB_PASSWORD=你的密码  DB_NAME=fitness
```

**重要**：必须设置 `DB_PASSWORD` 环境变量，否则服务无法启动。

#### 5. 添加 Python 项目

在宝塔 Python 项目管理器中：

| 设置项         | 值                                                        |
|----------------|-----------------------------------------------------------|
| 项目名称       | fitness                                                   |
| 路径           | `/www/wwwroot/fitness`                                    |
| Python 版本    | 3.9 或更高                                                |
| 框架           | Flask                                                     |
| 启动方式       | gunicorn                                                  |
| 启动文件       | `app:create_app()`                                        |
| 监听端口       | `5000`                                                    |
| 环境变量       | 添加 `DB_PASSWORD=你的密码`（必填）                         |

点击添加后，面板会自动安装依赖并启动。

#### 6. 设置 Nginx 反向代理

在宝塔网站管理中，添加站点或修改已有站点：

- 域名：你的域名
- 设置 → 反向代理 → 添加：
  - **代理名称**：fitness
  - **目标 URL**：`http://127.0.0.1:5000`

#### 7. 配置数据库表

项目启动后会自动创建表并初始化一周计划。也可手动执行：

```bash
mysql -u root -p fitness < /www/wwwroot/fitness/sql.txt
```

---

### 方案三：使用已有的 deploy.sh（一键脚本）

如果服务器已安装 Docker，直接用 SSH 执行：

```bash
# 上传项目到服务器后
cd /www/wwwroot/fitness
bash deploy.sh
```

---

## 访问地址

| 页面     | 路径       | 说明           |
|----------|------------|----------------|
| 计划管理 | `/plans`   | 编辑每日训练计划 |
| 本周训练 | `/week`    | 开始训练/对换   |
| 打卡墙   | `/checkin` | 查看打卡记录    |

---

## 自定义配置

### 修改端口

编辑 `docker-compose.yml`：

```yaml
ports:
  - "5000:5000"  # 左侧改为想要的端口，如 8080
```

### 数据备份

```bash
# Docker 方式
docker run --rm -v mysql_data:/data -v $(pwd):/backup alpine tar czf /backup/fitness_$(date +%Y%m%d).tar.gz -C /data .

# 非 Docker 方式直接用宝塔 MySQL 备份功能即可
```

### 常用命令（Docker 方式）

```bash
docker compose logs -f web    # 查看日志
docker compose down           # 停止
docker compose up -d --build  # 重新构建并启动
```
