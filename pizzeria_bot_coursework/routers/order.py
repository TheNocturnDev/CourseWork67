from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from database import get_menu_item, save_order
from keyboards import menu_keyboard, confirm_keyboard
from states import OrderStates

router = Router()

@router.message(Command("order"))
async def begin_order(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(OrderStates.choosing_pizza)
    await message.answer("Выберите пиццу:", reply_markup=await menu_keyboard())

@router.callback_query(OrderStates.choosing_pizza, F.data.startswith("pizza:"))
async def choose_pizza(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split(":")[1])
    item = await get_menu_item(item_id)
    if item is None:
        await callback.answer("Эта позиция больше недоступна.", show_alert=True)
        return

    await state.update_data(item_id=item_id)
    await state.set_state(OrderStates.entering_quantity)
    await callback.message.answer(
        f"Вы выбрали: {item[1]}.\nВведите количество (от 1 до 20):"
    )
    await callback.answer()

@router.message(OrderStates.entering_quantity)
async def enter_quantity(message: Message, state: FSMContext):
    try:
        quantity = int(message.text)
    except (ValueError, TypeError):
        await message.answer("Введите целое число от 1 до 20.")
        return

    if not 1 <= quantity <= 20:
        await message.answer("Количество должно быть от 1 до 20. Попробуйте ещё раз.")
        return

    await state.update_data(quantity=quantity)
    await state.set_state(OrderStates.entering_address)
    await message.answer("Введите адрес доставки:")

@router.message(OrderStates.entering_address)
async def enter_address(message: Message, state: FSMContext):
    address = (message.text or "").strip()
    if len(address) < 5:
        await message.answer("Укажите более подробный адрес.")
        return

    data = await state.get_data()
    item = await get_menu_item(data["item_id"])
    if item is None:
        await state.clear()
        await message.answer("К сожалению, позиция меню не найдена. Начните заново: /order")
        return

    total = item[3] * data["quantity"]
    await state.update_data(address=address)
    await state.set_state(OrderStates.confirming)
    await message.answer(
        "Проверьте заказ:\n\n"
        f"Пицца: {item[1]}\n"
        f"Количество: {data['quantity']}\n"
        f"Адрес: {address}\n"
        f"Итого: {total:,} сум\n\n"
        "Подтвердить заказ?",
        reply_markup=confirm_keyboard()
    )

@router.callback_query(OrderStates.confirming, F.data == "order:confirm")
async def confirm_order(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    item = await get_menu_item(data["item_id"])
    if item is None:
        await state.clear()
        await callback.message.answer("Не удалось найти товар. Начните заново: /order")
        await callback.answer()
        return

    total = await save_order(
        callback.from_user, item, data["quantity"], data["address"]
    )
    await state.clear()
    await callback.message.answer(
        f"✅ Заказ принят!\n{item[1]} × {data['quantity']}\n"
        f"Сумма: {total:,} сум\nСпасибо за заказ!"
    )
    await callback.answer()

@router.callback_query(OrderStates.confirming, F.data == "order:cancel")
async def cancel_order(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Заказ отменён. Чтобы оформить новый, отправьте /order.")
    await callback.answer()

@router.message(Command("cancel"))
async def cancel_by_command(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Текущий процесс отменён.")
