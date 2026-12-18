from db.database import get_db
from db.queries import INSERT_TASK, GET_USER_TASKS, UPDATE_TASK, DELETE_TASK, GET_STATS


def add_task(user_id: int, title: str):
    conn = get_db()
    conn.execute(INSERT_TASK, (user_id, title))
    conn.commit()
    conn.close()


def get_tasks(telegram_id: int):
    conn = get_db()
    rows = conn.execute(GET_USER_TASKS, (telegram_id, )).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def done_task(task_id: int, user_id: int):
    conn = get_db()
    result = conn.execute(UPDATE_TASK, (task_id, user_id))
    conn.commit()
    conn.close()
    return result.rowcount > 0


def delete_task(task_id: int, user_id: int):
    conn = get_db()
    result = conn.execute(DELETE_TASK, (task_id, user_id))
    conn.commit()
    conn.close()
    return result.rowcount > 0


def get_stats(user_id: int):
    conn = get_db()
    row = conn.execute(GET_STATS, (user_id, )).fetchone()
    conn.close()
    return dict(row) if row else {'total': 0, 'done': 0, 'not_done': 0}