import os
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / 'tasks.db')
LOG_DIR = str(BASE_DIR / 'logs')
LOG_FILE = str(BASE_DIR / 'logs' / 'error.log')


def ensure_log_dir():
    """建立 logs 目錄（若不存在）。"""
    os.makedirs(LOG_DIR, exist_ok=True)


def log_error(message):
    """將錯誤訊息附加寫入 error.log。"""
    try:
        ensure_log_dir()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(LOG_FILE, 'a', encoding='utf-8') as log_file:
            log_file.write(f'[{timestamp}] {message}\n')
    except PermissionError:
        pass


def get_db_connection():
    """取得 SQLite 連線並設定 row_factory。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row):
    """將 sqlite3.Row 轉為字典。"""
    return {
        'id': row['id'],
        'title': row['title'],
        'description': row['description'],
        'done': row['done'],
        'created_at': row['created_at'],
    }


def internal_error_response(exc):
    """記錄例外並回傳通用 500 錯誤。"""
    log_error(f'{exc} | DB_PATH={DB_PATH}')
    return jsonify({
        'error': 'Internal Server Error',
        'message': '伺服器處理失敗，請稍後再試',
    }), 500


def verify_database():
    """啟動時確認資料庫與 tasks 資料表存在。"""
    if not os.path.isfile(DB_PATH):
        raise FileNotFoundError(f'tasks.db 不存在: {DB_PATH}')
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute('SELECT 1 FROM tasks LIMIT 1')
    finally:
        conn.close()


verify_database()


def parse_task_id(task_id):
    """將路徑參數轉為整數，失敗回傳 None。"""
    try:
        return int(task_id)
    except (TypeError, ValueError):
        return None


@app.route('/api/tasks', methods=['GET'])
def get_all_tasks():
    """取得所有任務。"""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks ORDER BY id')
        rows = cursor.fetchall()
        data = [row_to_dict(row) for row in rows]
        return jsonify({
            'message': '成功取得任務列表',
            'data': data,
        }), 200
    except Exception as exc:
        return internal_error_response(exc)
    finally:
        if conn is not None:
            conn.close()


@app.route('/api/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    """取得單一任務。"""
    task_pk = parse_task_id(task_id)
    if task_pk is None:
        return jsonify({
            'error': 'Not Found',
            'message': f'找不到 ID 為 {task_id} 的任務',
        }), 404

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_pk,))
        row = cursor.fetchone()
        if row is None:
            return jsonify({
                'error': 'Not Found',
                'message': f'找不到 ID 為 {task_pk} 的任務',
            }), 404
        return jsonify({
            'message': '成功取得任務',
            'data': row_to_dict(row),
        }), 200
    except Exception as exc:
        return internal_error_response(exc)
    finally:
        if conn is not None:
            conn.close()


@app.route('/api/tasks', methods=['POST'])
def create_task():
    """新增任務。"""
    data = request.get_json(silent=True)
    if data is None or not data.get('title'):
        return jsonify({
            'error': 'Bad Request',
            'message': '請求內容必須是合法 JSON，且 title 為必填欄位',
        }), 400

    title = data['title']
    description = data.get('description')

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO tasks (title, description, done) VALUES (?, ?, ?)',
            (title, description, 0),
        )
        conn.commit()
        new_id = cursor.lastrowid
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (new_id,))
        row = cursor.fetchone()
        return jsonify({
            'message': '任務建立成功',
            'data': row_to_dict(row),
        }), 201
    except Exception as exc:
        return internal_error_response(exc)
    finally:
        if conn is not None:
            conn.close()


@app.route('/api/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    """全量更新任務。"""
    task_pk = parse_task_id(task_id)
    if task_pk is None:
        return jsonify({
            'error': 'Not Found',
            'message': f'找不到 ID 為 {task_id} 的任務',
        }), 404

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({
            'error': 'Bad Request',
            'message': '請求內容必須是合法 JSON，且 title 為必填欄位',
        }), 400

    title = data.get('title')
    if not title:
        return jsonify({
            'error': 'Bad Request',
            'message': '請求內容必須是合法 JSON，且 title 為必填欄位',
        }), 400

    description = data.get('description')
    done = data.get('done', 0)

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM tasks WHERE id = ?', (task_pk,))
        if cursor.fetchone() is None:
            return jsonify({
                'error': 'Not Found',
                'message': f'找不到 ID 為 {task_pk} 的任務',
            }), 404

        cursor.execute(
            '''
            UPDATE tasks
            SET title = ?, description = ?, done = ?
            WHERE id = ?
            ''',
            (title, description, done, task_pk),
        )
        conn.commit()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_pk,))
        row = cursor.fetchone()
        return jsonify({
            'message': '任務更新成功',
            'data': row_to_dict(row),
        }), 200
    except Exception as exc:
        return internal_error_response(exc)
    finally:
        if conn is not None:
            conn.close()


@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    """刪除任務。"""
    task_pk = parse_task_id(task_id)
    if task_pk is None:
        return jsonify({
            'error': 'Not Found',
            'message': f'找不到 ID 為 {task_id} 的任務',
        }), 404

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM tasks WHERE id = ?', (task_pk,))
        if cursor.fetchone() is None:
            return jsonify({
                'error': 'Not Found',
                'message': f'找不到 ID 為 {task_pk} 的任務',
            }), 404

        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_pk,))
        conn.commit()
        return jsonify({
            'message': f'ID 為 {task_pk} 的任務已刪除',
        }), 200
    except Exception as exc:
        return internal_error_response(exc)
    finally:
        if conn is not None:
            conn.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
