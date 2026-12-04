from aiogram.fsm.state import State, StatesGroup


class Book(StatesGroup):
    breed = State()
    service = State()
    day = State()
    time = State()
    pet = State()
    notes = State()
    confirm = State()
