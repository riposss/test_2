from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from db.users import create_user, get_user
from db.tasks import add_task, get_tasks, done_task, delete_task, get_stats
from src.keyboards import task_buttons


router = Router()


class Task(StatesGroup):
    waiting_title = State()
    waiting_done = State()
    waiting_delete = State()


@router.message(CommandStart())
async def cmd_start(message: Message):
    create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.full_name
    )

    await message.answer(
        f"Привет, {message.from_user.full_name}!\n"
        "Я твой личный трекер задач.\n\n"
        "/add - добавить задачу\n"
        "/tasks - список задач\n"
        "/done - выполнить задачу\n"
        "/delete - удалить задачу\n"
        "/stats - статистика"
    )


@router.message(Command('add'))
async def cmd_add(message: Message, state: FSMContext):
    user = get_user(message.from_user.id)

    if not user:
        await message.answer("Сначала напиши /start")
        return

    await state.set_state(Task.waiting_title)
    await message.answer("Введите название задачи:")


@router.message(Task.waiting_title, F.text)
async def task_title(message: Message, state: FSMContext):
    user = get_user(message.from_user.id)

    add_task(user['id'], message.text)

    await message.answer("Задача добавлена!")
    await state.clear()


@router.message(Command('tasks'))
async def cmd_tasks(message: Message):
    tasks = get_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач!")
        return

    for i, task in enumerate(tasks, 1):
        mark = '✅' if task['is_done'] else '⬜'

        text = f"{i}. {mark} {task['title']}"

        if task['is_done']:
            await message.answer(text)
        else:
            await message.answer(
                text,
                reply_markup=task_buttons(task['id'])
            )

@router.message(Command('done'))
async def cmd_done(message: Message, state: FSMContext):
    await state.set_state(Task.waiting_done)
    await message.answer("Введите номер выполненной задачи:")


@router.message(Task.waiting_done, F.text)
async def task_done(message: Message, state: FSMContext):
    tasks = get_tasks(message.from_user.id)
    user = get_user(message.from_user.id)

    if not message.text.isdigit():
        await message.answer("Введите число!")
        return

    number = int(message.text)

    if number < 1 or number > len(tasks):
        await message.answer("Задача не найдена!")
        return

    task = tasks[number - 1]

    if done_task(task['id'], user['id']):
        await message.answer("Задача выполнена! ✅")
    else:
        await message.answer("Задача не найдена!")

    await state.clear()

@router.message(Command('delete'))
async def cmd_delete(message: Message, state: FSMContext):
    await state.set_state(Task.waiting_delete)
    await message.answer("Введите номер задачи для удаления:")


@router.message(Task.waiting_delete, F.text)
async def task_delete(message: Message, state: FSMContext):
    tasks = get_tasks(message.from_user.id)
    user = get_user(message.from_user.id)

    if not message.text.isdigit():
        await message.answer("Введите число!")
        return

    number = int(message.text)

    if number < 1 or number > len(tasks):
        await message.answer("Задача не найдена!")
        return

    task = tasks[number - 1]

    if delete_task(task['id'], user['id']):
        await message.answer("Задача удалена!")
    else:
        await message.answer("Задача не найдена!")

    await state.clear()

@router.message(Command('stats'))
async def cmd_stats(message: Message):
    user = get_user(message.from_user.id)

    if not user:
        await message.answer("Сначала напиши /start")
        return

    stats = get_stats(user['id'])

    await message.answer(
        f"Твоя статистика:\n\n"
        f"Всего задач: {stats['total']}\n"
        f"Выполнено: {stats['done']}\n"
        f"Не выполнено: {stats['not_done']}"
    )

@router.callback_query(F.data.startswith('done_'))
async def callback_done(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    task_id = int(callback.data.split('_')[1])

    if not user:
        await callback.answer("Сначала напиши /start")
        return

    if done_task(task_id, user['id']):
        await callback.answer("Задача выполнена!")
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.edit_text(
            callback.message.text.replace('⬜', '✅', 1)
        )
    else:
        await callback.answer("Задача не найдена!", show_alert=True)