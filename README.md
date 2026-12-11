# Discord Bot Python (`discord.py` 2.x)

Bot Discord viết bằng Python sử dụng thư viện `discord.py` 2.x, hỗ trợ **Slash Commands (`/`)**, **Cogs** theo module, cấu hình qua `.env` và kiểm tra quyền hạn rõ ràng.

## Cấu trúc thư mục

```text
.
├── hanny/
│   ├── __init__.py
│   ├── hanny.py            # Tệp khởi chạy chính của bot
│   ├── client.py           # Khởi tạo DiscordBot, tự động tải plugin, sync slash command
│   ├── config.py           # Đọc và kiểm tra cấu hình từ biến môi trường
│   ├── utils.py            # Các hàm tiện ích thuần Python (dice, poll, choice)
│   └── plugin/
│       ├── __init__.py     # Tự động phát hiện các plugin hợp lệ
│       ├── general/
│       │   ├── __init__.py # Lệnh chung: /ping, /help, /avatar, /userinfo, /serverinfo
│       │   └── events.py   # Sự kiện của plugin general
│       ├── fun/
│       │   ├── __init__.py # Lệnh giải trí: /roll, /choose, /poll
│       │   └── events.py   # Sự kiện của plugin fun
│       └── moderator/
│           ├── __init__.py # Lệnh quản trị: /clear, /timeout, /kick, /ban
│           └── events.py   # Sự kiện của moderator (ban, unban, remove, timeout, delete)
├── tests/
│   ├── test_config.py
│   ├── test_plugins.py
│   └── test_utils.py
├── .env.example
└── requirements.txt
```

## Tính năng & Lệnh

### Chung (`GeneralCog`)
- `/ping` (hoặc `!ping`): Kiểm tra độ trễ WebSocket của bot.
- `/help`: Hiển thị danh sách tất cả slash command.
- `/avatar [member]`: Xem avatar độ phân giải gốc của thành viên.
- `/userinfo [member]`: Xem thông tin tài khoản, ngày tạo, ngày vào server và roles.
- `/serverinfo`: Xem thông tin tổng quan của server.

### Giải trí (`FunCog`)
- `/roll [dice]`: Tung xúc xắc dạng `NdM` (ví dụ `1d6`, `2d20`, `d12`).
- `/choose <options>`: Chọn ngẫu nhiên một phương án trong danh sách cách nhau bởi dấu `,`.
- `/poll <question> <options>`: Tạo bình chọn tối đa 10 lựa chọn kèm reaction `1️⃣`–`🔟`.

### Quản trị (`ModerationCog`)
- `/clear <amount>`: Xoá 1–100 tin nhắn gần nhất trong kênh (cần quyền `Manage Messages`).
- `/timeout <member> <minutes> [reason]`: Timeout thành viên từ 1 đến 40320 phút (cần quyền `Moderate Members`).
- `/kick <member> [reason]`: Kick thành viên khỏi server (cần quyền `Kick Members`).
- `/ban <member> [reason]`: Ban thành viên khỏi server (cần quyền `Ban Members`).

## Hướng dẫn cài đặt và chạy

1. **Yêu cầu:** Python 3.10 trở lên.
2. **Tạo bot trên Discord Developer Portal:**
   - Truy cập [Discord Developer Portal](https://discord.com/developers/applications) và tạo Application mới.
   - Vào mục **Bot** → lấy **Token**.
   - Bật **Server Members Intent** và **Message Content Intent** trong phần *Privileged Gateway Intents*.
   - Vào **OAuth2 → URL Generator**, chọn scope `bot` và `applications.commands`, cấp quyền phù hợp rồi mời bot vào server.

3. **Cài đặt thư viện:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Trên Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Cấu hình `.env`:**
   ```bash
   cp .env.example .env
   ```
   Mở `.env` và điền `DISCORD_TOKEN` của bạn. Nếu muốn slash command cập nhật ngay lập tức trong một server test, điền thêm `GUILD_ID`.

5. **Chạy bot:**
   ```bash
   python3 hanny/hanny.py
   ```
   (Hoặc chạy dưới dạng module: `python3 -m hanny.hanny`)

## Chạy unit test

```bash
python3 -m unittest discover -s tests -v
```
