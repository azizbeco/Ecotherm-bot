from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import CallbackQuery
import xmlrpc.client
import asyncio
from dotenv import load_dotenv
import os

load_dotenv()
token = os.environ.get('TOKEN')
url = os.environ.get('URL')
db = os.environ.get('DB')
username = os.environ.get('USERNAME')
password = os.environ.get('PASSWORD')

bot = Bot(token=token)
dp = Dispatcher()
router = Router()



def get_odoo_connection():
    """Odoo bilan bog'lanish"""
    common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(url))
    uid = common.authenticate(db, username, password, {})
    models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(url))
    return models, uid


@router.callback_query(F.data == "confirm_order")
async def confirm_order_callback(callback: CallbackQuery):
    models , uid = get_odoo_connection()

    if not uid:
        print("No uid found")
        return

    # Bu yerda Odoo modeliga murojaat qilib, buyurtmani tasdiqlash kodi
    # Masalan, buyurtma raqamini caption dan olish va uni tasdiqlash
    try:
        order_name = callback.message.caption.split(":")[-1].strip() # Buyurtma raqamini olish

        MODEL = 'sale.order'
        METHOD = 'search_read'
        domain = [['name', '=', order_name]]
        fields = ['id', 'name', 'confirm_by_client']
        order = models.execute_kw(db, uid, password, MODEL, METHOD, [domain], {'fields': fields})

        MODEL = 'sale.order'
        METHOD = 'write'
        order_id = order[0]['id']
        sale_order = models.execute_kw(db, uid, password, MODEL, METHOD, [[order_id],{'confirm_by_client': 'confirmed'}])

        name = order[0]['name']
        await callback.answer("✅ Buyurtma tasdiqlandi!", show_alert=True)

        await callback.message.edit_caption(
            caption=callback.message.caption + f"\n\n✅ Buyurtma #{name} TASDIQLANGAN",
            reply_markup=None
        )

    except Exception as e:
        await callback.answer("❌ Xatolik yuz berdi!", show_alert=True)

@router.callback_query(F.data == "cancel_order")
async def confirm_order_callback(callback: CallbackQuery):
    models, uid = get_odoo_connection()

    if not uid:
        print("No uid found")
        return

    # Bu yerda Odoo modeliga murojaat qilib, buyurtmani tasdiqlash kodini yozing
    # Masalan, buyurtma raqamini caption dan olish va uni tasdiqlash
    try:
        order_name = callback.message.caption.split(":")[-1].strip()  # Buyurtma raqamini olish

        MODEL = 'sale.order'
        METHOD = 'search_read'
        domain = [['name', '=', order_name]]
        fields = ['id', 'name', 'confirm_by_client']
        order = models.execute_kw(db, uid, password, MODEL, METHOD, [domain], {'fields': fields})

        MODEL = 'sale.order'
        METHOD = 'write'
        order_id = order[0]['id']
        sale_order = models.execute_kw(db, uid, password, MODEL, METHOD,
                                       [[order_id], {'confirm_by_client': 'cancelled'}])

        name = order[0]['name']
        await callback.answer("❌ Buyurtma bekor qilindi!", show_alert=True)

        await callback.message.edit_caption(
            caption=callback.message.caption + f"\n\n❌ Buyurtma #{name} BEKOR QILINDI",
            reply_markup=None
        )

    except Exception as e:
        await callback.answer("❌ Xatolik yuz berdi!", show_alert=True)




dp.include_router(router)

async def main():
    print("🤖 Bot ishga tushdi va callbacklarni kutmoqda...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())