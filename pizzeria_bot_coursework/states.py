from aiogram.fsm.state import State, StatesGroup

class OrderStates(StatesGroup):
    choosing_pizza = State()
    entering_quantity = State()
    entering_address = State()
    confirming = State()
