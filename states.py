"""
Состояния FSM для создания объявления
"""

from aiogram.fsm.state import StatesGroup, State


class NewPost(StatesGroup):
    photos     = State()   # ожидание фото
    category   = State()   # выбор категории
    brand      = State()   # выбор бренда
    model      = State()   # выбор / ввод модели
    model_text = State()   # ручной ввод модели
    storage    = State()   # выбор памяти
    battery    = State()   # процент АКБ (только для iPhone)
    condition  = State()   # выбор состояния
    cond_text  = State()   # ручной ввод состояния
    kit        = State()   # выбор комплектности
    price      = State()   # ввод цены
    address    = State()   # ввод адреса
    preview    = State()   # предпросмотр
    schedule   = State()   # выбор времени публикации
    custom_dt  = State()   # ввод даты/времени вручную


class EditPost(StatesGroup):
    choosing   = State()   # выбор поля для редактирования
    photos     = State()
    category   = State()
    brand      = State()
    model      = State()
    model_text = State()
    storage    = State()
    condition  = State()
    cond_text  = State()
    kit        = State()
    price      = State()


class AdminStates(StatesGroup):
    add_user   = State()   # ввод user_id для добавления
    del_user   = State()   # ввод user_id для удаления


class RescheduleStates(StatesGroup):
    choosing   = State()
    custom_dt  = State()
