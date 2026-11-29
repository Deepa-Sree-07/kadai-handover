"""Fictional 'Anbu Stores' demo data (all names are made up)."""
from datetime import timedelta

from . import db, services

YESTERDAY = ("Murugan", "Evening", "Pay the tea powder bill today. Sugar stock came, five bags received. "
             "Refill the chilled water cooler. Owner said don't give credit to new customers.")
TODAY = ("Priya", "Morning", "Kumar ordered two oil tins. He will come tomorrow. Milk delivery has not arrived. "
         "The owner said to keep the new rice bags in the back. Call Selvi about her pending order. "
         "Bread delivery is expected in the evening.")


def seed(reset: bool = False) -> None:
    db.init()
    with db.conn() as c:
        if reset:
            c.execute("DELETE FROM items"); c.execute("DELETE FROM handovers"); c.execute("DELETE FROM settings")
        elif c.execute("SELECT COUNT(*) n FROM handovers").fetchone()["n"] or db.get_setting("seeded"):
            return
    now = services.now()
    y = (now - timedelta(days=1)).replace(hour=19, minute=30)
    h1 = services.create_handover(YESTERDAY[0], YESTERDAY[1], YESTERDAY[2], when=y, is_demo=True)
    for i in h1["items"]:
        if "water cooler" in i["title"].lower():
            services.update_status(i["id"], "done")
    services.create_handover(TODAY[0], TODAY[1], TODAY[2], when=now.replace(hour=8, minute=15), is_demo=True)
    db.set_setting("shop_name", "Anbu Stores")
    db.set_setting("seeded", "1")
