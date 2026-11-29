from . import start, user_menu

def setup_routers(dp):
    dp.include_router(start.router)
    dp.include_router(user_menu.router)
