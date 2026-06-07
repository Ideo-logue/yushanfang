#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🏮 独家御膳房 — 网页版后端
零依赖，纯 Python 内置模块
运行: python server.py
"""

import http.server
import json
import sqlite3
import os
import sys
import uuid
import socket
from urllib.parse import urlparse, parse_qs

# 修复 Windows 中文控制台编码问题
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

PORT = 8080
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yushanfang.db')

# ============================================================
#  数据库初始化
# ============================================================

def init_db():
    """初始化数据库和示例菜单"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # 菜单表
    cur.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT DEFAULT '',
            spicy INTEGER DEFAULT 0,
            cook_time TEXT DEFAULT '',
            emoji TEXT DEFAULT '🍽️',
            is_available INTEGER DEFAULT 1,
            sort_order INTEGER DEFAULT 0
        )
    ''')

    # 订单表
    cur.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            user_name TEXT DEFAULT '小主',
            items TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            note TEXT DEFAULT '',
            chef_note TEXT DEFAULT '',
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 检查是否已有菜单数据
    cur.execute('SELECT COUNT(*) FROM menu_items')
    count = cur.fetchone()[0]

    if count == 0:
        # 插入示例菜单
        menu_data = [
            ('红烧排骨', '荤菜', '独家秘制酱料，小火慢炖两小时，肉质酥烂入口即化', 1, '45分钟', '🥩', 10),
            ('糖醋里脊', '荤菜', '外酥里嫩，酸甜适口，一口一个停不下来', 0, '30分钟', '🥩', 9),
            ('番茄炒蛋', '荤菜', '经典家常味道，酸甜可口，鸡蛋嫩滑', 0, '15分钟', '🥚', 8),
            ('水煮鱼片', '荤菜', '麻辣鲜香，鱼片嫩滑，绝对过瘾', 3, '35分钟', '🐟', 7),
            ('回锅肉', '荤菜', '肥而不腻，下饭神器', 2, '25分钟', '🥩', 6),
            ('蒜蓉西兰花', '素菜', '新鲜西兰花配蒜蓉，清淡爽口，营养健康', 0, '10分钟', '🥬', 10),
            ('麻婆豆腐', '素菜', '麻辣鲜香，嫩滑入味，下饭神器', 3, '20分钟', '🫘', 9),
            ('清炒时蔬', '素菜', '当日新鲜时蔬，简单调味，原汁原味', 0, '8分钟', '🥗', 8),
            ('番茄蛋花汤', '汤品', '鲜美清淡，暖心暖胃', 0, '10分钟', '🍲', 10),
            ('莲藕排骨汤', '汤品', '慢炖三小时，汤浓藕糯，滋补养生', 0, '180分钟', '🍲', 9),
            ('酸辣汤', '汤品', '酸辣开胃，料足味浓', 2, '20分钟', '🍲', 8),
            ('双皮奶', '甜品', '奶香浓郁，口感细腻丝滑，冰凉甜蜜', 0, '60分钟', '🍰', 10),
            ('杨枝甘露', '甜品', '芒果西柚椰奶完美融合，清甜解腻', 0, '20分钟', '🥭', 9),
            ('红豆沙', '甜品', '细腻绵密，甜而不腻，暖到心里', 0, '40分钟', '🫘', 8),
            ('蛋炒饭', '主食', '粒粒分明的黄金蛋炒饭，简单却美味', 0, '10分钟', '🍚', 10),
            ('秘制炸酱面', '主食', '独家炸酱配方，面条劲道，酱香浓郁', 1, '25分钟', '🍜', 9),
            ('手工水饺', '主食', '皮薄馅大，现包现煮', 0, '30分钟', '🥟', 8),
        ]

        cur.executemany(
            'INSERT INTO menu_items (name, category, description, spicy, cook_time, emoji, sort_order) '
            'VALUES (?, ?, ?, ?, ?, ?, ?)',
            menu_data
        )
        print(f'✅ 已导入 {len(menu_data)} 道菜品')

    conn.commit()
    conn.close()


# ============================================================
#  API 处理
# ============================================================

def get_menu(category=None):
    """获取菜单"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if category and category != '全部':
        cur.execute(
            'SELECT * FROM menu_items WHERE is_available=1 AND category=? ORDER BY sort_order DESC, id ASC',
            (category,)
        )
    else:
        cur.execute(
            'SELECT * FROM menu_items WHERE is_available=1 ORDER BY sort_order DESC, id ASC'
        )

    rows = cur.fetchall()
    # 按分类分组
    menu_map = {}
    category_order = ['荤菜', '素菜', '汤品', '甜品', '主食']

    for row in rows:
        item = dict(row)
        cat = item['category']
        if cat not in menu_map:
            menu_map[cat] = []
        menu_map[cat].append(item)

    grouped = []
    categories = []
    for cat in category_order:
        if cat in menu_map:
            grouped.append({'category': cat, 'items': menu_map[cat]})
            categories.append(cat)

    conn.close()
    return {
        'list': [dict(r) for r in rows],
        'grouped': grouped,
        'categories': categories
    }


def submit_order(user_name, items, note=''):
    """提交订单"""
    if not items or len(items) == 0:
        return None, '请至少选择一道菜品'

    order_id = uuid.uuid4().hex[:12].upper()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        'INSERT INTO orders (id, user_name, items, status, note) VALUES (?, ?, ?, ?, ?)',
        (order_id, user_name or '小主', json.dumps(items, ensure_ascii=False), 'pending', note)
    )
    conn.commit()
    conn.close()

    return order_id, None


def get_orders(user_name=None):
    """获取订单列表"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if user_name:
        cur.execute(
            'SELECT * FROM orders WHERE user_name=? ORDER BY create_time DESC LIMIT 50',
            (user_name,)
        )
    else:
        cur.execute(
            'SELECT * FROM orders ORDER BY create_time DESC LIMIT 50'
        )

    rows = cur.fetchall()
    orders = []
    for row in rows:
        order = dict(row)
        order['items'] = json.loads(order['items'])
        orders.append(order)

    conn.close()
    return orders


def update_order_status(order_id, status, chef_note=''):
    """更新订单状态"""
    valid_statuses = ['pending', 'accepted', 'cooking', 'completed', 'cancelled']
    if status not in valid_statuses:
        return False, f'无效状态: {status}'

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # 检查订单是否存在
    cur.execute('SELECT * FROM orders WHERE id=?', (order_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False, '订单不存在'

    # 状态流转规则
    current_status = row[4]  # status 字段索引
    flow = {
        'pending': ['accepted', 'cancelled'],
        'accepted': ['cooking'],
        'cooking': ['completed'],
        'completed': [],
        'cancelled': []
    }

    allowed = flow.get(current_status, [])
    if status not in allowed:
        conn.close()
        return False, f'不能从「{current_status}」变为「{status}」'

    cur.execute(
        'UPDATE orders SET status=?, chef_note=?, update_time=CURRENT_TIMESTAMP WHERE id=?',
        (status, chef_note, order_id)
    )
    conn.commit()
    conn.close()

    messages = {
        'accepted': '大厨已接单，正在准备食材！',
        'cooking': '大厨开始烹饪啦，请稍候～',
        'completed': '御膳完成！请享用～',
        'cancelled': '订单已取消'
    }
    return True, messages.get(status, '状态已更新')


# ============================================================
#  HTTP 服务器
# ============================================================

class YushanfangHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        """美化日志输出"""
        print(f'  📡 {args[0]}')

    def send_json(self, data, status=200):
        """发送 JSON 响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def send_file(self, filepath, content_type='text/html; charset=utf-8'):
        """发送静态文件"""
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_json({'error': 'File not found'}, 404)

    def do_OPTIONS(self):
        """处理预检请求"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == '/' or path == '/index.html':
            # 返回主页
            html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
            self.send_file(html_path)

        elif path == '/api/menu':
            category = params.get('category', [None])[0]
            menu = get_menu(category)
            self.send_json({'success': True, 'data': menu})

        elif path == '/api/orders':
            user = params.get('user', [None])[0]
            orders = get_orders(user)
            self.send_json({'success': True, 'data': orders})

        else:
            self.send_json({'error': 'Not found'}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # 读取请求体
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else b'{}'

        try:
            data = json.loads(body.decode('utf-8'))
        except json.JSONDecodeError:
            self.send_json({'success': False, 'error': '无效的 JSON'}, 400)
            return

        if path == '/api/orders':
            user_name = data.get('userName', '小主')
            items = data.get('items', [])
            note = data.get('note', '')

            order_id, error = submit_order(user_name, items, note)
            if error:
                self.send_json({'success': False, 'error': error}, 400)
            else:
                self.send_json({
                    'success': True,
                    'data': {
                        'orderId': order_id,
                        'message': '下单成功！您的御厨正在备菜中～'
                    }
                })
        else:
            self.send_json({'error': 'Not found'}, 404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else b'{}'

        try:
            data = json.loads(body.decode('utf-8'))
        except json.JSONDecodeError:
            self.send_json({'success': False, 'error': '无效的 JSON'}, 400)
            return

        # PUT /api/orders/:id
        if path.startswith('/api/orders/'):
            order_id = path.split('/')[-1]
            status = data.get('status', '')
            chef_note = data.get('chefNote', '')

            ok, msg = update_order_status(order_id, status, chef_note)
            if ok:
                self.send_json({'success': True, 'data': {'message': msg}})
            else:
                self.send_json({'success': False, 'error': msg}, 400)
        else:
            self.send_json({'error': 'Not found'}, 404)


def get_local_ip():
    """获取本机局域网 IP"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return '127.0.0.1'


# ============================================================
#  启动
# ============================================================

if __name__ == '__main__':
    init_db()

    local_ip = get_local_ip()

    print()
    print('  ╔══════════════════════════════════════╗')
    print('  ║        🏮  独家御膳房  🏮           ║')
    print('  ║        专属定制 · 只为你烹饪        ║')
    print('  ╚══════════════════════════════════════╝')
    print()
    print(f'  ✅ 御膳房已开启！')
    print()
    print(f'  📱 本机访问: http://localhost:{PORT}')
    print(f'  📱 手机访问: http://{local_ip}:{PORT}')
    print()
    print(f'  💡 使用方法:')
    print(f'     1. 确保手机和电脑在同一 WiFi')
    print(f'     2. 手机浏览器打开上面的地址')
    print(f'     3. 女友用「我下的单」视角下单')
    print(f'     4. 你用「收到的单」视角接单')
    print()
    print(f'  ⌨️  按 Ctrl+C 停止服务')
    print()

    server = http.server.HTTPServer(('0.0.0.0', PORT), YushanfangHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n\n  👋 御膳房打烊了，下次再见～\n')
        server.shutdown()
